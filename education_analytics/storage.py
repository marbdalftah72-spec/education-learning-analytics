"""In-memory repository with JSON persistence (standard library only)."""
from __future__ import annotations
import json
from pathlib import Path
from .errors import DuplicateError, NotFoundError, PersistenceError
from .models import Learner, Course, Unit, Assessment, Enrollment, Submission, LearningEvent

class Repository:
    def __init__(self):
        self.learners={}; self.courses={}; self.units={}; self.assessments={}
        self.enrollments=[]; self.submissions=[]; self.events=[]

    # -- creation -------------------------------------------------------
    def add_learner(self, learner):
        if learner.id in self.learners: raise DuplicateError(f"learner exists: {learner.id}")
        if any(x.email==learner.email for x in self.learners.values()):
            raise DuplicateError(f"email already registered: {learner.email}")
        self.learners[learner.id]=learner; return learner
    def add_course(self, course):
        if course.id in self.courses: raise DuplicateError(f"course exists: {course.id}")
        self.courses[course.id]=course; return course
    def add_unit(self, unit):
        self.get_course(unit.course_id)
        if unit.id in self.units: raise DuplicateError(f"unit exists: {unit.id}")
        self.units[unit.id]=unit; return unit
    def add_assessment(self, assessment):
        self.get_course(assessment.course_id)
        if assessment.id in self.assessments: raise DuplicateError(f"assessment exists: {assessment.id}")
        self.assessments[assessment.id]=assessment; return assessment
    def add_enrollment(self, enrollment):
        self.get_learner(enrollment.learner_id); self.get_course(enrollment.course_id)
        self.enrollments.append(enrollment); return enrollment
    def add_submission(self, submission):
        self.get_learner(submission.learner_id); self.get_assessment(submission.assessment_id)
        self.submissions.append(submission); return submission
    def add_event(self, event):
        self.get_learner(event.learner_id); self.get_course(event.course_id)
        self.events.append(event); return event

    # -- lookup ---------------------------------------------------------
    def get_learner(self, learner_id):
        try: return self.learners[learner_id]
        except KeyError as exc: raise NotFoundError(f"learner not found: {learner_id}") from exc
    def get_course(self, course_id):
        try: return self.courses[course_id]
        except KeyError as exc: raise NotFoundError(f"course not found: {course_id}") from exc
    def get_unit(self, unit_id):
        try: return self.units[unit_id]
        except KeyError as exc: raise NotFoundError(f"unit not found: {unit_id}") from exc
    def get_assessment(self, assessment_id):
        try: return self.assessments[assessment_id]
        except KeyError as exc: raise NotFoundError(f"assessment not found: {assessment_id}") from exc

    def counts(self):
        return {"learners":len(self.learners),"courses":len(self.courses),
                "units":len(self.units),"assessments":len(self.assessments),
                "enrollments":len(self.enrollments),"submissions":len(self.submissions),
                "events":len(self.events)}

    def to_dict(self):
        return {
            "learners":[x.to_dict() for x in self.learners.values()],
            "courses":[x.to_dict() for x in self.courses.values()],
            "units":[x.to_dict() for x in self.units.values()],
            "assessments":[x.to_dict() for x in self.assessments.values()],
            "enrollments":[x.to_dict() for x in self.enrollments],
            "submissions":[x.to_dict() for x in self.submissions],
            "events":[x.to_dict() for x in self.events],
        }

    @classmethod
    def from_dict(cls, data):
        repo=cls()
        for d in data.get("learners",[]): repo.add_learner(Learner.from_dict(d))
        for d in data.get("courses",[]): repo.add_course(Course.from_dict(d))
        for d in data.get("units",[]): repo.add_unit(Unit.from_dict(d))
        for d in data.get("assessments",[]): repo.add_assessment(Assessment.from_dict(d))
        for d in data.get("enrollments",[]): repo.add_enrollment(Enrollment.from_dict(d))
        for d in data.get("submissions",[]): repo.add_submission(Submission.from_dict(d))
        for d in data.get("events",[]): repo.add_event(LearningEvent.from_dict(d))
        return repo

    def save(self, path):
        path=Path(path)
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(self.to_dict(),indent=2,sort_keys=True),encoding="utf-8")
        except OSError as exc: raise PersistenceError(str(exc)) from exc
        return str(path)

    @classmethod
    def load(cls, path):
        try: data=json.loads(Path(path).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc: raise PersistenceError(str(exc)) from exc
        return cls.from_dict(data)
