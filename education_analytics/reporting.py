"""Learner, course, and platform reports in dict, Markdown, and CSV forms."""
from __future__ import annotations
import csv, io, json
from .analytics import AnalyticsService, summary_stats
from .assessment import grade_letter, feedback_for
from .cohorts import CohortService
from .engagement import EngagementService
from .progress import ProgressService, mastery_level
from .risk import RiskService

class ReportService:
    def __init__(self, repo, settings=None):
        self.repo=repo; self.settings=settings
        self.analytics=AnalyticsService(repo)
        self.engagement=EngagementService(repo)
        self.progress=ProgressService(repo)
        self.cohorts=CohortService(repo)
        self.risk=RiskService(repo,settings)
    def learner_report(self, learner_id, today=None):
        learner=self.repo.get_learner(learner_id)
        average=self.analytics.learner_average(learner_id)
        courses=[]
        for e in self.repo.enrollments:
            if e.learner_id!=learner_id: continue
            item=dict(e.to_dict())
            item["progress"]=self.progress.course_progress(learner_id,e.course_id)
            item["average"]=self.analytics.learner_average(learner_id,e.course_id)
            courses.append(item)
        return {"learner":learner.to_dict(),"average":average,
                "grade":grade_letter(average) if average else "N/A",
                "mastery_level":mastery_level(average),
                "feedback":feedback_for(average),
                "engagement_minutes":self.engagement.total_minutes(learner_id=learner_id),
                "active_days":self.engagement.active_days(learner_id),
                "engagement_score":self.engagement.engagement_score(learner_id),
                "streak_days":self.progress.learner_streak(learner_id),
                "improvement":self.analytics.improvement(learner_id),
                "risk":self.risk.learner_risk(learner_id,today),
                "courses":courses,
                "trend":self.analytics.score_trend(learner_id)}
    def course_report(self, course_id):
        course=self.repo.get_course(course_id)
        enrollments=[e for e in self.repo.enrollments if e.course_id==course_id]
        return {"course":course.to_dict(),"stats":self.analytics.course_stats(course_id),
                "enrollments":len(enrollments),
                "active":sum(1 for e in enrollments if e.status=="active"),
                "completed":sum(1 for e in enrollments if e.status=="completed"),
                "engagement_minutes":self.engagement.total_minutes(course_id=course_id),
                "top_learners":self.analytics.top_learners(5,course_id)}
    def platform_report(self, today=None):
        return {"counts":self.repo.counts(),
                "overall_stats":summary_stats(self.analytics.all_percentages()),
                "cohorts":self.cohorts.compare_cohorts(),
                "courses":[self.course_report(c.id) for c in self.repo.courses.values()],
                "top_learners":self.analytics.top_learners(10),
                "at_risk":self.risk.at_risk_learners(today=today)}

def render_markdown(report):
    lines=["# Learning Analytics Report",""]
    if "learner" in report:
        l=report["learner"]
        lines += [f"## Learner: {l['name']} ({l['id']})","",
                  f"- Cohort: {l['cohort']}",f"- Average: {report['average']}%",
                  f"- Grade: {report['grade']}",f"- Mastery: {report['mastery_level']}",
                  f"- Engagement minutes: {report['engagement_minutes']}",
                  f"- Active days: {report['active_days']}",
                  f"- Feedback: {report['feedback']}",""]
        for c in report.get("courses",[]):
            lines.append(f"- Course {c['course_id']}: {c['status']}, "
                         f"{c['progress']['completion_pct']}% complete, average {c['average']}%")
    elif "counts" in report:
        lines.append("## Platform counts"); lines.append("")
        for k,v in report["counts"].items(): lines.append(f"- {k}: {v}")
        lines += ["","## Top learners",""]
        for r in report.get("top_learners",[]):
            lines.append(f"- {r['name']} ({r['learner_id']}): {r['average']}%")
        lines += ["","## At risk",""]
        for r in report.get("at_risk",[]):
            lines.append(f"- {r['learner_id']}: risk {r['risk_score']} ({r['risk_level']})")
    elif "course" in report:
        c=report["course"]
        lines += [f"## Course: {c['title']} ({c['id']})","",
                  f"- Enrollments: {report['enrollments']}",
                  f"- Completed: {report['completed']}",
                  f"- Mean score: {report['stats']['mean']}%"]
    else:
        lines.append("```json"); lines.append(json.dumps(report,indent=2)); lines.append("```")
    return "\n".join(lines)+"\n"

def learners_csv(repo):
    analytics=AnalyticsService(repo); engagement=EngagementService(repo)
    buf=io.StringIO(); writer=csv.writer(buf)
    writer.writerow(["learner_id","name","email","cohort","average","engagement_minutes"])
    for l in sorted(repo.learners.values(),key=lambda x:x.id):
        writer.writerow([l.id,l.name,l.email,l.cohort,
                         analytics.learner_average(l.id),
                         engagement.total_minutes(learner_id=l.id)])
    return buf.getvalue()
