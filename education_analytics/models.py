"""Core domain records. All records are plain dataclasses with dict round-trips."""
from __future__ import annotations
from dataclasses import dataclass, asdict
from .validation import (ensure_non_empty, validate_id, validate_email,
    validate_score, validate_positive, validate_date_string, validate_choice)

LEVELS={"beginner","intermediate","advanced","all"}
ENROLLMENT_STATUSES={"active","completed","dropped","paused"}
ASSESSMENT_KINDS={"quiz","assignment","project","exam","lab"}
EVENT_KINDS={"login","view","unit_complete","submit","forum","video","practice"}

@dataclass
class Learner:
    id: str; name: str; email: str; cohort: str="default"; joined_on: str="2026-01-01"
    def __post_init__(self):
        self.id=validate_id(self.id,"learner id"); self.name=ensure_non_empty(self.name,"name")
        self.email=validate_email(self.email); self.cohort=ensure_non_empty(self.cohort,"cohort")
        self.joined_on=validate_date_string(self.joined_on,"joined_on")
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls,d): return cls(**d)

@dataclass
class Course:
    id: str; title: str; category: str="general"; level: str="all"; duration_hours: float=10.0
    def __post_init__(self):
        self.id=validate_id(self.id,"course id"); self.title=ensure_non_empty(self.title,"title")
        self.category=ensure_non_empty(self.category,"category").lower()
        self.level=validate_choice(str(self.level).lower(),LEVELS,"level")
        self.duration_hours=validate_positive(self.duration_hours,"duration_hours")
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls,d): return cls(**d)

@dataclass
class Unit:
    id: str; course_id: str; title: str; order: int=1; minutes: int=30
    def __post_init__(self):
        self.id=validate_id(self.id,"unit id"); self.course_id=validate_id(self.course_id,"course_id")
        self.title=ensure_non_empty(self.title,"title")
        self.order=int(validate_positive(self.order,"order"))
        self.minutes=int(validate_positive(self.minutes,"minutes"))
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls,d): return cls(**d)

@dataclass
class Assessment:
    id: str; course_id: str; title: str; max_score: float=100.0; weight: float=1.0; kind: str="quiz"
    def __post_init__(self):
        self.id=validate_id(self.id,"assessment id"); self.course_id=validate_id(self.course_id,"course_id")
        self.title=ensure_non_empty(self.title,"title")
        self.max_score=validate_positive(self.max_score,"max_score")
        self.weight=validate_positive(self.weight,"weight")
        self.kind=validate_choice(str(self.kind).lower(),ASSESSMENT_KINDS,"kind")
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls,d): return cls(**d)

@dataclass
class Enrollment:
    learner_id: str; course_id: str; enrolled_on: str="2026-01-01"; status: str="active"
    def __post_init__(self):
        self.learner_id=validate_id(self.learner_id,"learner_id")
        self.course_id=validate_id(self.course_id,"course_id")
        self.enrolled_on=validate_date_string(self.enrolled_on,"enrolled_on")
        self.status=validate_choice(str(self.status).lower(),ENROLLMENT_STATUSES,"status")
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls,d): return cls(**d)

@dataclass
class Submission:
    learner_id: str; assessment_id: str; score: float; submitted_on: str="2026-01-01"; attempts: int=1
    def __post_init__(self):
        self.learner_id=validate_id(self.learner_id,"learner_id")
        self.assessment_id=validate_id(self.assessment_id,"assessment_id")
        self.score=validate_score(self.score, 1000000)  # upper bound checked against assessment in services
        self.submitted_on=validate_date_string(self.submitted_on,"submitted_on")
        self.attempts=int(validate_positive(self.attempts,"attempts"))
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls,d): return cls(**d)

@dataclass
class LearningEvent:
    learner_id: str; course_id: str; kind: str="view"; minutes: int=0
    occurred_on: str="2026-01-01"; unit_id: str=""
    def __post_init__(self):
        self.learner_id=validate_id(self.learner_id,"learner_id")
        self.course_id=validate_id(self.course_id,"course_id")
        self.kind=validate_choice(str(self.kind).lower(),EVENT_KINDS,"kind")
        self.minutes=int(validate_positive(self.minutes,"minutes",allow_zero=True))
        self.occurred_on=validate_date_string(self.occurred_on,"occurred_on")
        if self.unit_id: self.unit_id=validate_id(self.unit_id,"unit_id")
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls,d): return cls(**d)
