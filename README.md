# B2B ICP & Lead Qualification Engine

**Score. Qualify. Prioritise.**

![Python](https://img.shields.io/badge/Python-3.11+-3776AB)
![Tests](https://img.shields.io/badge/Local%20Tests-25%20Passed-brightgreen)
![License](https://img.shields.io/badge/License-MIT-blue)
![Version](https://img.shields.io/badge/Version-0.2.0--Beta-orange)
![Dependencies](https://img.shields.io/badge/API%20Keys-Not%20Required-green)

A configurable, explainable B2B lead qualification engine built for GTM, Revenue Operations and Sales teams.

## Product Overview

Transform structured inbound lead data into actionable qualification decisions using deterministic weighted scoring.

Originally developed as part of Builder Track 2027, this project evolved into a standalone commercial agent skill following an inbound invitation from Agensi.

**Marketplace:** [B2B ICP & Lead Qualification on Agensi](https://www.agensi.io/skills/b2b-icp-lead-qualification)  
**Status:** Approved and live on Agensi as of December 4, 2026 (IST).

## Business Problem

Revenue teams spend valuable time manually evaluating leads, applying inconsistent qualification criteria and identifying incomplete prospect information.

This engine provides a repeatable, transparent framework for prioritising prospects against a configurable ICP.

## Key Features

- Explainable lead scoring from 0 to 100
- Configurable ICP criteria and qualification thresholds
- Five weighted qualification dimensions
- Five lead priority tiers
- Three qualification decisions
- Missing-data detection and coverage analysis
- Single-lead JSON and batch CSV processing
- Offline scoring without external API keys
- 25 passing local automated tests
- Portable agent skill packaging

## Architecture

```mermaid
flowchart TD
    A[JSON or CSV Lead Input] --> B[Input Validation]
    C[YAML ICP Configuration] --> D[Weighted Scoring Engine]
    B --> D
    D --> E[Data Coverage Analysis]
    E --> F[Qualification Decision]
    F --> G[JSON or CSV Output]
```

## Default Scoring Model

| Qualification Dimension | Weight |
|---|---:|
| Company size | 25% |
| Budget range | 30% |
| Industry | 20% |
| Decision-maker seniority | 15% |
| Lead source | 10% |
| Total | 100% |

Default qualification threshold: 60/100.

Weights and criteria can be customised through YAML configuration without changing the Python code.

## Product Demonstration

Example results using fictional B2B prospects:

| Company | Score | Priority | Decision | Coverage |
|---|---:|---|---|---:|
| TechNova | 96 | Hot | Qualified | 100% |
| FinCore | 79 | Warm | Qualified | 100% |
| RetailWorks | 52 | Cold | Not qualified | 100% |
| MicroBiz | 22 | Nurture | Not qualified | 100% |
| UnknownCo | 28 | - | Needs review | 30% |

The engine differentiates between high-fit prospects, lower-fit prospects and incomplete lead records.

## Technology Stack

- Python 3.11+
- PyYAML
- pytest
- JSON and CSV
- Git and GitHub
- SKILL.md agent skill packaging
- AI-assisted software development

## Installation

```bash
git clone https://github.com/kartikeyj94-maker/b2b-icp-lead-scorer.git
cd b2b-icp-lead-scorer

python3 -m venv .venv
source .venv/bin/activate

python -m pip install .
```

Windows users should activate their virtual environment using the appropriate shell command.

## Usage

### Score an individual lead

```bash
python skill.py examples/lead.json
```

### Score multiple leads

```bash
python skill.py examples/leads.csv --output results.csv
```

### Customise qualification criteria

```bash
cp lead_scorer/icp_criteria.yaml custom.yaml
python skill.py examples/lead.json --config custom.yaml
```

Edit custom.yaml to match your business requirements.

### Python interface

```python
from skill import score_lead

# lead_data is a dictionary containing categorical inputs
result = score_lead(lead_data, config_path=None)
```

## Testing

```bash
python -m pip install ".[dev]"
python -m pytest -q
```

Latest verified local result:

    25 passed in 0.11s

Tested on macOS ARM64 with Python 3.13.

## Configuration Rules

- Weights must be positive integers summing to 100.
- Scoring values must be integers between 0 and 100.
- Qualification thresholds must be between 40 and 85.
- Complete-data priority tiers: hot >=85, warm >= threshold, cold >=40, nurture >=20, and disqualified otherwise.
- Missing or unmapped categories are treated as unknown.
- Scores use Python rounding to the nearest integer.
- Inputs use categorical strings rather than raw employee counts or unrestricted job titles.
- CSV inputs must contain the relevant field headers.
- Existing output files are never overwritten.

## Privacy and Limitations

No external API keys or network calls are required during scoring.

Output contains company information rather than individual contact details.

This beta does not independently source prospects, perform live AI enrichment, verify email deliverability or integrate directly with CRM platforms.

Scoring quality depends on input accuracy and configured business criteria. Validate thresholds against your own leads before operational deployment. No predictive accuracy guarantee is provided.

## Roadmap

### Current release: v0.2.0 Beta

- Deterministic scoring engine
- Configurable ICP rules
- Batch qualification
- Explainable decisions
- Missing-data handling
- Agent skill packaging

### Future iterations

- LLM-assisted qualification
- Automated company research
- External enrichment APIs
- CRM integration
- Buying-signal analysis
- Evaluation against labelled lead datasets

## Development Approach

Built using AI-assisted engineering as part of my transition from commercial operations into GTM Engineering and applied AI.

The development process included solution design, implementation, debugging, automated testing, documentation, packaging and marketplace submission.

Original Project 2 scoring concepts were adapted into this standalone package. Future changes to either project should be reviewed to prevent implementation drift.

## About the Author

**Kartikey Jain — Commercial Operator Who Builds**

Combining commercial experience across B2B technology, Revenue Operations, strategic partnerships and enterprise integrations with hands-on Python, APIs and AI automation.

MBA — TIAS School for Business and Society, Netherlands.

- [LinkedIn](https://www.linkedin.com/in/kartikeyjain94/)
- [GitHub](https://github.com/kartikeyj94-maker)
- [Builder Track 2027](https://github.com/kartikeyj94-maker/builder-track-2027)

## License

MIT License. See LICENSE for details.

Copyright (c) 2026 Kartikey Jain.
