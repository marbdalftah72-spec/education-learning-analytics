"""Engagement measurement from learning events."""
from __future__ import annotations
from collections import Counter
from .models import LearningEvent
from .utils import parse_date, clamp, round2

class EngagementService:
    def __init__(self, repo): self.repo=repo
    def record_event(self, learner_id, course_id, kind="view", minutes=0,
                     occurred_on="2026-01-01", unit_id=""):
        return self.repo.add_event(LearningEvent(
            learner_id,course_id,kind,minutes,occurred_on,unit_id))
    def events_for_learner(self, learner_id):
        self.repo.get_learner(learner_id)
        return [e for e in self.repo.events if e.learner_id==learner_id]
    def events_for_course(self, course_id):
        self.repo.get_course(course_id)
        return [e for e in self.repo.events if e.course_id==course_id]
    def total_minutes(self, learner_id=None, course_id=None):
        rows=self.repo.events
        if learner_id: rows=[e for e in rows if e.learner_id==learner_id]
        if course_id: rows=[e for e in rows if e.course_id==course_id]
        return sum(e.minutes for e in rows)
    def active_days(self, learner_id):
        return len({e.occurred_on for e in self.events_for_learner(learner_id)})
    def counts_by_kind(self, learner_id=None):
        rows=self.events_for_learner(learner_id) if learner_id else self.repo.events
        return dict(Counter(e.kind for e in rows))
    def last_active_on(self, learner_id):
        rows=self.events_for_learner(learner_id)
        return max((e.occurred_on for e in rows), default=None)
    def days_since_active(self, learner_id, today):
        last=self.last_active_on(learner_id)
        if last is None: return None
        return (parse_date(today)-parse_date(last)).days
    def engagement_score(self, learner_id, target_minutes=600, target_days=10):
        minutes=self.total_minutes(learner_id=learner_id)
        days=self.active_days(learner_id)
        minute_part=clamp(100*minutes/max(1,target_minutes))
        day_part=clamp(100*days/max(1,target_days))
        return round2(0.6*minute_part+0.4*day_part)
    def weekly_minutes(self, learner_id):
        buckets={}
        for e in self.events_for_learner(learner_id):
            d=parse_date(e.occurred_on); key=f"{d.isocalendar()[0]}-W{d.isocalendar()[1]:02d}"
            buckets[key]=buckets.get(key,0)+e.minutes
        return dict(sorted(buckets.items()))
