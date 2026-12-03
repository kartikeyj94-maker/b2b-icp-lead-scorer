---
name: icp-lead-scorer
description: Score structured inbound B2B leads against a configurable ICP with weighted criteria, explainable results, missing-data coverage and CSV batch processing. Use when the user wants to qualify existing lead records; does not research or enrich companies.
---

# ICP Lead Scorer

Use this skill to evaluate supplied lead data. No external API keys or research tools are needed. Do not invent missing fields or claim to have verified any data.

## Setup

Requires Python 3.11 or newer and PyYAML. From the extracted skill directory, install with `python -m pip install .` in a virtual environment, or install PyYAML separately. See README.md for examples. Ask permission before installing dependencies or writing files.

## Workflow

1. Ask for the buyer's ICP and lead data. The bundled YAML is an illustrative default, not a universal ICP. Ask whether to use it or a custom configuration.
2. Map supplied data to the fields below. Never guess unknown values. Leave them blank or null.
3. Execute `python skill.py lead.json --config path/to/rules.yaml` (omit --config for default). For CSV, execute `python skill.py leads.csv --output results.csv`. Only use user-approved paths; output files must not already exist.
4. Report score, decision, coverage and breakdown. Explain missing or unmapped fields. Do not treat incomplete data as confirmed poor fit. Do not send leads to external services.

## Input

Default required strings: `email`, `full_name`, `company`, `source`. Optional strings: `company_size`, `budget_range`, `industry`, `job_title`, `country`, `message`, `phone`, `utm_campaign`. Only configured scoring fields affect scores. Default source values: demo_request, pricing_page, webinar, content_download, contact_form. See `lead_scorer/icp_criteria.yaml` for all categories and weights. Country is optional and can be configured as a scoring field. Required fields can be adjusted in YAML, but company is always required.

## Output

Score is confirmed weighted points (0–100). Coverage is the percentage of configured weight with mapped data. Missing or unmapped fields earn no confirmed points but remain unknown. `decision` is qualified if confirmed score reaches the threshold, not_qualified if even the maximum possible score cannot reach it, otherwise needs_review. `tier` is null when coverage is incomplete. `breakdown` explains field status, weight and points. Invalid input returns an error; invalid configuration raises an error. No LLM or keyword-based score boosts are used.

This skill does not perform live enrichment, CRM updates, email verification or deduplication. Email checks are format-only.
