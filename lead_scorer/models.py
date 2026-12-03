from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class LeadTier(str, Enum):
    HOT = "hot"
    WARM = "warm"
    COLD = "cold"
    NURTURE = "nurture"
    DISQUALIFIED = "disqualified"


@dataclass
class Lead:
    email: str
    full_name: str
    company: str
    source: str
    phone: str | None = None
    job_title: str | None = None
    company_size: str | None = None
    industry: str | None = None
    budget_range: str | None = None
    message: str | None = None
    country: str | None = None
    utm_campaign: str | None = None
    qualification_score: int | None = None
    tier: LeadTier | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "email": self.email,
            "full_name": self.full_name,
            "company": self.company,
            "source": self.source,
            "phone": self.phone,
            "job_title": self.job_title,
            "company_size": self.company_size,
            "industry": self.industry,
            "budget_range": self.budget_range,
            "message": self.message,
            "country": self.country,
            "utm_campaign": self.utm_campaign,
            "qualification_score": self.qualification_score,
            "tier": self.tier.value if self.tier else None,
        }
