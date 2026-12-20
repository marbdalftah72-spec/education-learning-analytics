"""Cohort grouping, comparison, and retention."""
from __future__ import annotations
from .analytics import AnalyticsService, summary_stats
from .utils import mean, round2

class CohortService:
    def __init__(self, repo):
        self.repo=repo; self.analytics=AnalyticsService(repo)
    def cohort_names(self):
        return sorted({l.cohort for l in self.repo.learners.values()})
    def members(self, cohort):
        return [l for l in self.repo.learners.values() if l.cohort==cohort]
    def cohort_summary(self, cohort):
        members=self.members(cohort)
        averages=[self.analytics.learner_average(l.id) for l in members
                  if any(s.learner_id==l.id for s in self.repo.submissions)]
        enrollments=[e for e in self.repo.enrollments
                     if self.repo.get_learner(e.learner_id).cohort==cohort]
        return {"cohort":cohort,"learners":len(members),
                "average":round2(mean(averages)) if averages else 0.0,
                "stats":summary_stats(averages),
                "enrollments":len(enrollments),
                "completed":sum(1 for e in enrollments if e.status=="completed"),
                "dropped":sum(1 for e in enrollments if e.status=="dropped"),
                "retention_rate":self.retention_rate(cohort)}
    def retention_rate(self, cohort):
        rows=[e for e in self.repo.enrollments
              if self.repo.get_learner(e.learner_id).cohort==cohort]
        if not rows: return 0.0
        kept=sum(1 for e in rows if e.status in {"active","completed","paused"})
        return round2(100*kept/len(rows))
    def compare_cohorts(self):
        return sorted((self.cohort_summary(c) for c in self.cohort_names()),
                      key=lambda r:-r["average"])
