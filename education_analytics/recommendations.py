"""Course, next-unit, and study recommendations."""
from __future__ import annotations
from .enrollment import EnrollmentService
from .progress import ProgressService, mastery_level

LEVEL_ORDER={"beginner":0,"all":1,"intermediate":1,"advanced":2}

class RecommendationService:
    def __init__(self, repo):
        self.repo=repo; self.enrollments=EnrollmentService(repo)
        self.progress=ProgressService(repo)
    def recommend_courses(self, learner_id, interests=None, limit=5):
        learner=self.repo.get_learner(learner_id)
        interests={str(i).lower() for i in (interests or [])}
        enrolled={e.course_id for e in self.enrollments.enrollments_for_learner(learner_id)
                  if e.status in {"active","completed","paused"}}
        scored=[]
        for course in self.repo.courses.values():
            if course.id in enrolled: continue
            score=0; reasons=[]
            if course.category in interests:
                score+=50; reasons.append(f"matches interest: {course.category}")
            if course.level in {"beginner","all"}:
                score+=10; reasons.append("accessible starting level")
            score+=max(0,20-int(course.duration_hours))
            scored.append({"course_id":course.id,"title":course.title,
                           "category":course.category,"level":course.level,
                           "score":score,"reasons":reasons or ["broadens your catalogue"]})
        return sorted(scored,key=lambda r:(-r["score"],r["course_id"]))[:max(0,int(limit))]
    def next_unit(self, learner_id, course_id):
        progress=self.progress.course_progress(learner_id,course_id)
        if not progress["remaining_units"]: return None
        return self.repo.get_unit(progress["remaining_units"][0]).to_dict()
    def study_tips(self, average_pct):
        level=mastery_level(average_pct)
        tips={
            "expert":["Teach a peer or build a capstone project."],
            "mastery":["Try advanced problems under timed conditions."],
            "proficient":["Review errors and space repetition over a week."],
            "developing":["Revisit worked examples, then retry a short quiz."],
            "beginning":["Study in 25-minute blocks with immediate practice."],
            "not_started":["Start with the first unit and one practice set."],
        }
        return {"mastery_level":level,"tips":tips[level]}
