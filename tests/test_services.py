import pathlib, sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))

import unittest
from education_analytics import LearningAnalyticsAPI, build_demo_repository
from education_analytics.curriculum import CurriculumService
from education_analytics.enrollment import EnrollmentService
from education_analytics.errors import DuplicateError

class TestServices(unittest.TestCase):
    def setUp(self):
        self.repo=build_demo_repository(); self.api=LearningAnalyticsAPI(self.repo)
    def test_outline_units_sorted(self):
        outline=CurriculumService(self.repo).outline("PY101")
        self.assertEqual([u["order"] for u in outline["units"]],[1,2,3,4])
        self.assertEqual(outline["total_minutes"],180)
    def test_search_courses(self):
        self.assertEqual(len(self.api.search_courses("data")),2)
    def test_courses_by_category(self):
        rows=CurriculumService(self.repo).courses_by_category("programming")
        self.assertEqual([c.id for c in rows],["PY101"])
    def test_enroll_and_drop(self):
        svc=EnrollmentService(self.repo); svc.enroll("L002","UX110")
        self.assertTrue(svc.is_enrolled("L002","UX110"))
        svc.drop("L002","UX110")
        self.assertFalse(svc.is_enrolled("L002","UX110",statuses={"active"}))
    def test_double_enroll_rejected(self):
        with self.assertRaises(DuplicateError):
            EnrollmentService(self.repo).enroll("L001","DA201")
    def test_completion_rate(self):
        rate=EnrollmentService(self.repo).completion_rate("PY101")
        self.assertGreater(rate,0)
    def test_create_via_api(self):
        row=self.api.create_learner(id="L100",name="New Person",email="new@example.test")
        self.assertEqual(row["id"],"L100")
    def test_pause_resume(self):
        svc=EnrollmentService(self.repo); svc.pause("L002","PY101")
        self.assertEqual(svc.resume("L002","PY101").status,"active")

if __name__=="__main__": unittest.main()
