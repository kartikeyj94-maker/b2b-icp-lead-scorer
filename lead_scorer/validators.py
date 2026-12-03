from __future__ import annotations

import re
from dataclasses import dataclass

from lead_scorer.models import Lead

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@dataclass
class ValidationResult:
    valid: bool
    missing_fields: list[str]
    reason: str | None = None


class LeadValidator:
    def __init__(self, required_fields: list[str]):
        self.required_fields = required_fields

    def validate(self, data: dict) -> ValidationResult:
        missing = [f for f in self.required_fields if not data.get(f)]
        if missing:
            return ValidationResult(valid=False, missing_fields=missing,
                                    reason="missing_required_fields")

        email = data.get("email", "")
        if email and not EMAIL_RE.fullmatch(email):
            return ValidationResult(valid=False, missing_fields=[],
                                    reason="invalid_email")

        return ValidationResult(valid=True, missing_fields=[])

    def build_lead(self, data: dict) -> Lead:
        return Lead(
            email=data.get("email", ""),
            full_name=data.get("full_name", ""),
            company=data.get("company", ""),
            source=data.get("source", ""),
            phone=data.get("phone"),
            job_title=data.get("job_title"),
            company_size=data.get("company_size"),
            industry=data.get("industry"),
            budget_range=data.get("budget_range"),
            message=data.get("message"),
            country=data.get("country"),
            utm_campaign=data.get("utm_campaign"),
        )
