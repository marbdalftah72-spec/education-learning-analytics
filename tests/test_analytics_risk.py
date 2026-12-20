import pathlib, sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))

import unittest
from education_analytics import build_demo_repository
from education_analytics.analytics import summary_stats, distribution, percentile_rank, AnalyticsService
from education_analytics.cohorts import CohortService
from education_analytics.engagement import EngagementService
from education_analytics.risk import RiskService, risk_level, intervention_suggestions
from education_analytics.recommendations import RecommendationService

class TestAnalytics(unittest.TestCase):
    def setUp(self): self.repo=build_demo_repository()
    def test_summary(self):
        s=summary_stats([10,20,30]); self.assertEqual(s["mean"],20); self.assertEqual(s["count"],3)
    def test_summary_empty(self): self.assertEqual(summary_stats([])["count"],0)
    def test_distribution(self):
        d=distribution([50,65,95]); self.assertEqual(d["0-59"],1); self.assertEqual(d["90-100"],1)
    def test_percentile_rank(self): self.assertEqual(percentile_rank([10,20,30],20),50.0)
    def test_top_learner(self):
        top=AnalyticsService(self.repo).top_learners(1)
        self.assertEqual(len(top),1); self.assertGreater(top[0]["average"],80)
    def test_course_stats_pass_rate(self):
        stats=AnalyticsService(self.repo).course_stats("PY101")
        self.assertGreater(stats["pass_rate"],0)
    def test_trend_sorted(self):
        trend=AnalyticsService(self.repo).score_trend("L001")
        self.assertEqual([r["date"] for r in trend],sorted(r["date"] for r in trend))
    def test_cohorts(self):
        rows=CohortService(self.repo).compare_cohorts(); self.assertEqual(len(rows),2)
    def test_retention(self):
        self.assertGreater(CohortService(self.repo).retention_rate("2026-spring"),0)
    def test_engagement_minutes(self):
        self.assertGreater(EngagementService(self.repo).total_minutes(learner_id="L001"),0)
    def test_engagement_score_range(self):
        score=EngagementService(self.repo).engagement_score("L001")
        self.assertTrue(0<=score<=100)
    def test_weekly_minutes(self):
        self.assertTrue(EngagementService(self.repo).weekly_minutes("L001"))

class TestRiskRecommend(unittest.TestCase):
    def setUp(self): self.repo=build_demo_repository()
    def test_risk_levels(self):
        self.assertEqual(risk_level(90),"high"); self.assertEqual(risk_level(0),"minimal")
    def test_suggestions(self): self.assertTrue(intervention_suggestions("high"))
    def test_at_risk_sorted(self):
        rows=RiskService(self.repo).at_risk_learners(threshold=0,today="2026-04-01")
        scores=[r["risk_score"] for r in rows]; self.assertEqual(scores,sorted(scores,reverse=True))
    def test_recommend_excludes_enrolled(self):
        rows=RecommendationService(self.repo).recommend_courses("L001",["design"])
        self.assertNotIn("PY101",[r["course_id"] for r in rows])
        self.assertEqual(rows[0]["course_id"],"UX110")
    def test_next_unit(self):
        unit=RecommendationService(self.repo).next_unit("L003","PY101")
        self.assertIsNotNone(unit)
    def test_study_tips(self):
        self.assertEqual(RecommendationService(self.repo).study_tips(95)["mastery_level"],"expert")

if __name__=="__main__": unittest.main()
