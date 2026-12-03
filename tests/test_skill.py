"""Tests for the Agensi skill entry point.

All tests go through score_lead() — the public function buyers use.
We test behaviour, not internal classes.
"""

from pathlib import Path

import pytest

from skill import score_lead

CONFIG = Path(__file__).parents[1] / "lead_scorer" / "icp_criteria.yaml"


def hot_lead(**overrides):
    data = {
        "email": "jane.doe@acme.com",
        "full_name": "Jane Doe",
        "company": "Acme Corp",
        "source": "demo_request",
        "job_title": "c-level",
        "company_size": "201-1000",
        "industry": "technology",
        "budget_range": "100k+",
        "country": "US",
        "message": "Need demo ASAP, budget approved.",
    }
    data.update(overrides)
    return data


# --- Validation ---

class TestValidation:
    def test_missing_email_returns_error(self):
        data = hot_lead()
        del data["email"]
        result = score_lead(data, CONFIG)
        assert result["error"] == "missing_required_fields"
        assert "email" in result["missing_fields"]
        assert result["qualified"] is False

    def test_invalid_email_returns_error(self):
        result = score_lead(hot_lead(email="not-an-email"), CONFIG)
        assert result["error"] == "invalid_email"
        assert result["score"] is None

    def test_missing_company_returns_error(self):
        data = hot_lead()
        del data["company"]
        result = score_lead(data, CONFIG)
        assert result["error"] == "missing_required_fields"

    def test_valid_lead_has_no_error(self):
        result = score_lead(hot_lead(), CONFIG)
        assert result["error"] is None


# --- Scoring ---

class TestScoring:
    def test_hot_lead_scores_high(self):
        result = score_lead(hot_lead(), CONFIG)
        assert result["score"] >= 85

    def test_hot_lead_tier_is_hot(self):
        result = score_lead(hot_lead(), CONFIG)
        assert result["tier"] == "hot"

    def test_hot_lead_is_qualified(self):
        result = score_lead(hot_lead(), CONFIG)
        assert result["qualified"] is True

    def test_low_signal_lead_is_not_qualified(self):
        result = score_lead(hot_lead(
            email="low@example.com",
            source="contact_form",
            job_title="individual",
            company_size="1-10",
            budget_range="<10k",
            industry="other",
            message="Just browsing.",
        ), CONFIG)
        assert result["qualified"] is False
        assert result["tier"] in ("nurture", "disqualified", "cold")

    def test_score_is_integer_between_0_and_100(self):
        result = score_lead(hot_lead(email="range@example.com"), CONFIG)
        assert isinstance(result["score"], int)
        assert 0 <= result["score"] <= 100

    def test_lead_with_no_optional_fields_needs_review(self):
        result = score_lead({
            "email": "minimal@example.com",
            "full_name": "Minimal User",
            "company": "No Data Corp",
            "source": "contact_form",
        }, CONFIG)
        assert result["score"] is not None
        assert result["tier"] is None
        assert result["decision"] == "needs_review"


# --- Tiers ---

class TestTiers:
    def test_score_85_plus_is_hot(self):
        result = score_lead(hot_lead(email="tier1@example.com"), CONFIG)
        if result["score"] >= 85:
            assert result["tier"] == "hot"

    def test_disqualified_lead_is_not_qualified(self):
        result = score_lead({
            "email": "disq@example.com",
            "full_name": "Disq User",
            "company": "Bad Fit Inc",
            "source": "contact_form",
            "company_size": "1-10",
            "industry": "other",
            "job_title": "individual",
            "budget_range": "<10k",
        }, CONFIG)
        assert result["tier"] in ("nurture", "disqualified", "cold")
        assert result["qualified"] is False


# --- Output structure ---

class TestOutputStructure:
    def test_result_has_all_required_keys(self):
        result = score_lead(hot_lead(email="struct@example.com"), CONFIG)
        for key in ("score", "tier", "qualified", "decision", "error", "missing_fields", "lead"):
            assert key in result, f"Missing key: {key}"

    def test_lead_output_minimises_personal_data(self):
        result = score_lead(hot_lead(email="lead@example.com"), CONFIG)
        assert result["lead"] == {"company": "Acme Corp"}


def test_exact_score():
    assert score_lead(hot_lead())["score"] == 96

@pytest.mark.parametrize("value", [True, 123, [], {}])
def test_invalid_field_type(value):
    assert score_lead(hot_lead(email=value))["error"] == "invalid_field_type"

def test_invalid_input():
    assert score_lead([])["error"] == "invalid_input_type"

def test_missing_vs_negative():
    missing = score_lead(hot_lead(budget_range=None))
    low = score_lead(hot_lead(budget_range="<10k"))
    assert missing["breakdown"]["budget_range"]["status"] == "missing"
    assert low["breakdown"]["budget_range"]["status"] == "matched"
    assert missing["coverage"] == 70 and low["coverage"] == 100

def test_unmapped():
    r=score_lead(hot_lead(industry="unknown"))
    assert r["breakdown"]["industry"]["status"] == "unmapped"

def test_case_normalisation():
    assert score_lead(hot_lead(industry=" TECHNOLOGY "))["score"] == 96

def test_no_keyword_boost():
    assert score_lead(hot_lead(message="urgent demo"))["score"] == score_lead(hot_lead(message="no interest"))["score"]

def test_custom_config(tmp_path):
    import yaml
    c=yaml.safe_load(CONFIG.read_text()); c["qualification"]["weights"]={"industry":100}; c["qualification"]["scoring"]={"industry":{"technology":50}}
    p=tmp_path/"rules.yaml"; p.write_text(yaml.safe_dump(c))
    r=score_lead(hot_lead(),p)
    assert r["score"]==50 and r["tier"]=="cold" and not r["qualified"]
    c["qualification"]["weights"]["industry"]=99; p.write_text(yaml.safe_dump(c))
    with pytest.raises(ValueError): score_lead(hot_lead(),p)
