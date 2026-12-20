import pathlib, sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))

import io, json, tempfile, unittest
from contextlib import redirect_stdout
from pathlib import Path
from education_analytics import LearningAnalyticsAPI
from education_analytics.cli import main
from education_analytics.export import export_json, import_json, submissions_csv
from education_analytics.reporting import render_markdown, learners_csv
from education_analytics.scheduling import days_until, is_overdue, deadline_status, study_plan, weekly_schedule

class TestReporting(unittest.TestCase):
    def setUp(self): self.api=LearningAnalyticsAPI.demo()
    def test_learner_dashboard(self):
        d=self.api.learner_dashboard("L001")
        self.assertEqual(d["learner"]["id"],"L001"); self.assertIn("risk",d)
    def test_course_dashboard(self):
        self.assertEqual(self.api.course_dashboard("PY101")["course"]["id"],"PY101")
    def test_platform_dashboard(self):
        d=self.api.platform_dashboard(); self.assertEqual(d["counts"]["learners"],6)
    def test_markdown_learner(self):
        self.assertIn("Amina Adel",self.api.learner_markdown("L001"))
    def test_markdown_platform(self):
        self.assertIn("Platform counts",self.api.platform_markdown())
    def test_learners_csv_header(self):
        self.assertTrue(learners_csv(self.api.repo).startswith("learner_id,name"))
    def test_submissions_csv(self):
        self.assertIn("assessment_id",submissions_csv(self.api.repo))
    def test_export_import_json(self):
        clone=import_json(export_json(self.api.repo))
        self.assertEqual(clone.counts(),self.api.counts())

class TestScheduling(unittest.TestCase):
    def test_days_until(self): self.assertEqual(days_until("2026-01-10","2026-01-01"),9)
    def test_overdue(self): self.assertTrue(is_overdue("2026-01-01","2026-01-02"))
    def test_status(self):
        self.assertEqual(deadline_status("2026-01-01","2026-01-01"),"due_today")
        self.assertEqual(deadline_status("2026-02-01","2026-01-01"),"scheduled")
    def test_study_plan_total(self):
        plan=study_plan(100,3,"2026-01-01")
        self.assertEqual(sum(p["minutes"] for p in plan),100); self.assertEqual(len(plan),3)
    def test_weekly_schedule(self):
        rows=weekly_schedule([{"title":"A","minutes":60},{"title":"B","minutes":60}],60,"2026-01-01")
        self.assertEqual(len(rows),2)

class TestCLI(unittest.TestCase):
    def run_cli(self,args):
        buf=io.StringIO()
        with redirect_stdout(buf): code=main(args)
        return code,buf.getvalue()
    def test_demo(self):
        code,out=self.run_cli(["demo"]); self.assertEqual(code,0); self.assertIn("Report",out)
    def test_stats_json(self):
        code,out=self.run_cli(["stats"]); self.assertEqual(json.loads(out)["learners"],6)
    def test_report(self):
        code,out=self.run_cli(["report","L001"]); self.assertIn("Amina",out)
    def test_report_missing_learner(self):
        code,out=self.run_cli(["report","NOPE"]); self.assertEqual(code,2)
    def test_seed_and_analyze(self):
        with tempfile.TemporaryDirectory() as d:
            path=str(Path(d)/"seed.json")
            code,out=self.run_cli(["seed",path]); self.assertEqual(code,0)
            code,out=self.run_cli(["analyze",path,"--format","json"])
            self.assertEqual(json.loads(out)["counts"]["courses"],4)
    def test_top(self):
        code,out=self.run_cli(["top","--limit","2"]); self.assertEqual(len(out.strip().splitlines()),2)

if __name__=="__main__": unittest.main()
