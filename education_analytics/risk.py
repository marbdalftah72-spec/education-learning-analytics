"""Early-warning risk scoring and intervention suggestions."""
from __future__ import annotations
from .analytics import AnalyticsService
from .engagement import EngagementService
from .progress import ProgressService
from .utils import clamp, round2

def risk_level(score):
    score=float(score)
    if score>=70: return "high"
    if score>=45: return "medium"
    if score>=25: return "low"
    return "minimal"

def intervention_suggestions(level):
    return {
        "high":["Schedule a one-to-one check-in this week.",
                "Agree a short recovery plan with daily practice.",
                "Review missing assessments and reset deadlines."],
        "medium":["Send a progress nudge with the next unit.",
                  "Offer a practice set on the weakest topic."],
        "low":["Share encouragement and the next milestone."],
        "minimal":["Keep the current pace; offer extension material."],
    }.get(level, [])

class RiskService:
    def __init__(self, repo, settings=None):
        self.repo=repo; self.settings=settings
        self.analytics=AnalyticsService(repo)
        self.engagement=EngagementService(repo)
        self.progress=ProgressService(repo)
    def learner_risk(self, learner_id, today=None):
        self.repo.get_learner(learner_id)
        average=self.analytics.learner_average(learner_id)
        has_scores=any(s.learner_id==learner_id for s in self.repo.submissions)
        score_risk=clamp(100-average) if has_scores else 50.0
        engagement=self.engagement.engagement_score(learner_id)
        engagement_risk=clamp(100-engagement)
        inactive=0.0
        if today:
            days=self.engagement.days_since_active(learner_id,today)
            inactive=100.0 if days is None else clamp(days*5)
        total=round2(0.5*score_risk+0.3*engagement_risk+0.2*inactive)
        level=risk_level(total)
        return {"learner_id":learner_id,"average":average,
                "engagement_score":engagement,"risk_score":total,
                "risk_level":level,"suggestions":intervention_suggestions(level)}
    def at_risk_learners(self, threshold=45.0, today=None):
        rows=[self.learner_risk(l.id,today) for l in self.repo.learners.values()]
        return sorted((r for r in rows if r["risk_score"]>=threshold),
                      key=lambda r:-r["risk_score"])
