import pathlib, sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))

import unittest
from education_analytics import build_demo_repository
from education_analytics.assessment import grade_letter, is_passing, normalized_score, rubric_score, feedback_for, AssessmentService
from education_analytics.progress import completion_rate, mastery_level, streak_days, current_streak, ProgressService
from education_analytics.errors import ValidationError

class TestAssessment(unittest.TestCase):
    def setUp(self): self.repo=build_demo_repository()
    def test_grades(self):
        self.assertEqual([grade_letter(x) for x in (95,85,75,65,10)],["A","B","C","D","F"])
    def test_passing(self): self.assertTrue(is_passing(60)); self.assertFalse(is_passing(59))
    def test_normalized(self): self.assertEqual(normalized_score(25,50),50.0)
    def test_rubric(self): self.assertEqual(rubric_score([(9,10,1),(5,10,1)]),70.0)
    def test_rubric_empty(self):
        with self.assertRaises(ValidationError): rubric_score([])
    def test_feedback_varies(self): self.assertNotEqual(feedback_for(95),feedback_for(10))
    def test_learner_average_high(self):
        avg=AssessmentService(self.repo).learner_average("L001","PY101")
        self.assertGreater(avg,90)
    def test_missing_assessments(self):
        rows=AssessmentService(self.repo).missing_assessments("L002","DA201")
        self.assertEqual(len(rows),2)
    def test_over_max_rejected(self):
        with self.assertRaises(ValidationError):
            AssessmentService(self.repo).record_submission("L001","PY101-Q1",101)

class TestProgress(unittest.TestCase):
    def test_completion(self): self.assertEqual(completion_rate(1,4),25.0)
    def test_completion_zero_total(self): self.assertEqual(completion_rate(1,0),0.0)
    def test_mastery_levels(self):
        self.assertEqual(mastery_level(95),"expert"); self.assertEqual(mastery_level(0),"not_started")
    def test_streak(self):
        self.assertEqual(streak_days(["2026-01-01","2026-01-02","2026-01-04"]),2)
    def test_current_streak(self):
        self.assertEqual(current_streak(["2026-01-01","2026-01-02"],"2026-01-02"),2)
    def test_course_progress(self):
        repo=build_demo_repository()
        p=ProgressService(repo).course_progress("L001","PY101")
        self.assertEqual(p["completion_pct"],100.0)

if __name__=="__main__": unittest.main()
