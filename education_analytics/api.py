"""API-like facade: one object exposing every subsystem with plain dict results."""
from __future__ import annotations
from .analytics import AnalyticsService
from .assessment import AssessmentService
from .cohorts import CohortService
from .config import Settings
from .curriculum import CurriculumService
from .engagement import EngagementService
from .enrollment import EnrollmentService
from .export import export_json, export_learners_csv
from .models import Learner
from .progress import ProgressService
from .recommendations import RecommendationService
from .reporting import ReportService, render_markdown
from .risk import RiskService
from .seed import build_demo_repository
from .storage import Repository

class LearningAnalyticsAPI:
    """Embeddable facade. Methods return dicts/lists, ready for JSON encoding."""
    def __init__(self, repo=None, settings=None):
        self.repo=repo or Repository()
        self.settings=settings or Settings()
        self.curriculum=CurriculumService(self.repo)
        self.enrollments=EnrollmentService(self.repo)
        self.assessments=AssessmentService(self.repo,self.settings)
        self.engagement=EngagementService(self.repo)
        self.progress=ProgressService(self.repo)
        self.analytics=AnalyticsService(self.repo)
        self.cohorts=CohortService(self.repo)
        self.risk=RiskService(self.repo,self.settings)
        self.recommendations=RecommendationService(self.repo)
        self.reports=ReportService(self.repo,self.settings)

    @classmethod
    def demo(cls): return cls(build_demo_repository())
    @classmethod
    def from_file(cls, path): return cls(Repository.load(path))

    def create_learner(self, **kw): return self.repo.add_learner(Learner(**kw)).to_dict()
    def create_course(self, **kw): return self.curriculum.create_course(**kw).to_dict()
    def create_unit(self, **kw): return self.curriculum.create_unit(**kw).to_dict()
    def create_assessment(self, **kw): return self.curriculum.create_assessment(**kw).to_dict()
    def enroll(self, learner_id, course_id, enrolled_on="2026-01-01"):
        return self.enrollments.enroll(learner_id,course_id,enrolled_on).to_dict()
    def record_submission(self, **kw): return self.assessments.record_submission(**kw).to_dict()
    def record_event(self, **kw): return self.engagement.record_event(**kw).to_dict()
    def learner_dashboard(self, learner_id, today=None):
        return self.reports.learner_report(learner_id,today)
    def course_dashboard(self, course_id): return self.reports.course_report(course_id)
    def platform_dashboard(self, today=None): return self.reports.platform_report(today)
    def learner_markdown(self, learner_id, today=None):
        return render_markdown(self.learner_dashboard(learner_id,today))
    def platform_markdown(self, today=None):
        return render_markdown(self.platform_dashboard(today))
    def top_learners(self, limit=5, course_id=None):
        return self.analytics.top_learners(limit,course_id)
    def at_risk(self, threshold=45.0, today=None):
        return self.risk.at_risk_learners(threshold,today)
    def recommend_courses(self, learner_id, interests=None, limit=5):
        return self.recommendations.recommend_courses(learner_id,interests,limit)
    def cohort_summaries(self): return self.cohorts.compare_cohorts()
    def search_courses(self, query):
        return [c.to_dict() for c in self.curriculum.search_courses(query)]
    def counts(self): return self.repo.counts()
    def save(self, path): return self.repo.save(path)
    def export_json(self, path=None): return export_json(self.repo,path)
    def export_learners_csv(self, path=None): return export_learners_csv(self.repo,path)
