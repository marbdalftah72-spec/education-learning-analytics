"""Enrollment lifecycle."""
from __future__ import annotations
from .errors import DuplicateError, NotFoundError
from .models import Enrollment

class EnrollmentService:
    def __init__(self, repo): self.repo=repo
    def enroll(self, learner_id, course_id, enrolled_on="2026-01-01"):
        if self.is_enrolled(learner_id, course_id, statuses={"active","paused"}):
            raise DuplicateError(f"{learner_id} already enrolled in {course_id}")
        return self.repo.add_enrollment(Enrollment(learner_id,course_id,enrolled_on,"active"))
    def _find(self, learner_id, course_id):
        for e in self.repo.enrollments:
            if e.learner_id==learner_id and e.course_id==course_id and e.status in {"active","paused"}:
                return e
        raise NotFoundError(f"no active enrollment for {learner_id} in {course_id}")
    def drop(self, learner_id, course_id):
        e=self._find(learner_id,course_id); e.status="dropped"; return e
    def complete(self, learner_id, course_id):
        e=self._find(learner_id,course_id); e.status="completed"; return e
    def pause(self, learner_id, course_id):
        e=self._find(learner_id,course_id); e.status="paused"; return e
    def resume(self, learner_id, course_id):
        e=self._find(learner_id,course_id); e.status="active"; return e
    def is_enrolled(self, learner_id, course_id, statuses=None):
        statuses=statuses or {"active","paused","completed"}
        return any(e.learner_id==learner_id and e.course_id==course_id and e.status in statuses
                   for e in self.repo.enrollments)
    def enrollments_for_learner(self, learner_id):
        self.repo.get_learner(learner_id)
        return [e for e in self.repo.enrollments if e.learner_id==learner_id]
    def enrollments_for_course(self, course_id):
        self.repo.get_course(course_id)
        return [e for e in self.repo.enrollments if e.course_id==course_id]
    def learners_in_course(self, course_id, status="active"):
        return [self.repo.get_learner(e.learner_id)
                for e in self.enrollments_for_course(course_id) if e.status==status]
    def courses_for_learner(self, learner_id, status="active"):
        return [self.repo.get_course(e.course_id)
                for e in self.enrollments_for_learner(learner_id) if e.status==status]
    def completion_rate(self, course_id):
        rows=self.enrollments_for_course(course_id)
        if not rows: return 0.0
        return round(100*sum(1 for e in rows if e.status=="completed")/len(rows),2)
