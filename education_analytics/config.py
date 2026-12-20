"""Platform settings with validated thresholds."""
from __future__ import annotations
from dataclasses import dataclass, asdict
from .validation import validate_percentage, validate_positive

@dataclass
class Settings:
    passing_score: float = 60.0
    mastery_score: float = 85.0
    distinction_score: float = 90.0
    at_risk_threshold: float = 60.0
    inactive_days: int = 14
    minimum_engagement_minutes: int = 60
    page_size: int = 25

    def __post_init__(self):
        self.passing_score=validate_percentage(self.passing_score,"passing_score")
        self.mastery_score=validate_percentage(self.mastery_score,"mastery_score")
        self.distinction_score=validate_percentage(self.distinction_score,"distinction_score")
        self.at_risk_threshold=validate_percentage(self.at_risk_threshold,"at_risk_threshold")
        if self.mastery_score < self.passing_score:
            raise ValueError("mastery_score must be at least passing_score")
        self.inactive_days=int(validate_positive(self.inactive_days,"inactive_days"))
        self.minimum_engagement_minutes=int(validate_positive(self.minimum_engagement_minutes,"minimum_engagement_minutes",allow_zero=True))
        self.page_size=int(validate_positive(self.page_size,"page_size"))

    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls, data): return cls(**dict(data or {}))
