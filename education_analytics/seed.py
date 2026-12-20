"""Deterministic demonstration data (fictional people, example.test addresses)."""
from __future__ import annotations
from .models import Learner, Course, Unit, Assessment
from .storage import Repository
from .enrollment import EnrollmentService
from .assessment import AssessmentService
from .engagement import EngagementService

def build_demo_repository():
    repo=Repository()
    learners=[("L001","Amina Adel","amina@example.test","2026-spring"),
              ("L002","Omar Nasser","omar@example.test","2026-spring"),
              ("L003","Layla Hassan","layla@example.test","2026-spring"),
              ("L004","Karim Samy","karim@example.test","2026-autumn"),
              ("L005","Nour Eldin","nour@example.test","2026-autumn"),
              ("L006","Sara Mahmoud","sara@example.test","2026-autumn")]
    for lid,name,email,cohort in learners:
        repo.add_learner(Learner(lid,name,email,cohort,"2026-01-05"))
    courses=[("PY101","Python Foundations","programming","beginner",12),
             ("DA201","Data Analysis Essentials","data","intermediate",18),
             ("ML301","Machine Learning Basics","data","advanced",24),
             ("UX110","User Experience Design","design","beginner",8)]
    for cid,title,cat,level,hours in courses:
        repo.add_course(Course(cid,title,cat,level,hours))
    unit_plan={"PY101":["Variables","Control Flow","Functions","Files"],
               "DA201":["Tables","Cleaning","Charts","Reports"],
               "ML301":["Regression","Classification","Evaluation"],
               "UX110":["Research","Wireframes","Testing"]}
    for cid,titles in unit_plan.items():
        for i,title in enumerate(titles,1):
            repo.add_unit(Unit(f"{cid}-U{i}",cid,title,i,45))
        repo.add_assessment(Assessment(f"{cid}-Q1",cid,f"{cid} Quiz 1",100,1,"quiz"))
        repo.add_assessment(Assessment(f"{cid}-P1",cid,f"{cid} Project",50,2,"project"))
    enroll=EnrollmentService(repo); assess=AssessmentService(repo); engage=EngagementService(repo)
    plan=[("L001","PY101",96,47),("L002","PY101",78,36),("L003","PY101",64,28),
          ("L001","DA201",91,44),("L004","DA201",55,22),("L005","DA201",83,40),
          ("L005","ML301",88,42),("L006","ML301",49,18),("L003","UX110",92,45),
          ("L006","UX110",71,33)]
    for idx,(lid,cid,quiz,project) in enumerate(plan):
        enroll.enroll(lid,cid,"2026-01-10")
        assess.record_submission(lid,f"{cid}-Q1",quiz,f"2026-02-{10+idx:02d}")
        assess.record_submission(lid,f"{cid}-P1",project,f"2026-03-{10+idx:02d}")
        units=[u for u in repo.units.values() if u.course_id==cid]
        done=units if quiz>=85 else units[:2] if quiz>=60 else units[:1]
        for j,unit in enumerate(sorted(done,key=lambda u:u.order)):
            engage.record_event(lid,cid,"unit_complete",45,
                                f"2026-01-{12+j+idx:02d}",unit.id)
        engage.record_event(lid,cid,"practice",60,"2026-02-01")
        engage.record_event(lid,cid,"video",30,"2026-02-02")
    enroll.complete("L001","PY101"); enroll.complete("L003","UX110")
    return repo
