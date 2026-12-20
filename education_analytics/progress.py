"""Progress, completion, mastery, and study streaks."""
from __future__ import annotations
from datetime import timedelta
from .utils import parse_date, clamp, round2

def completion_rate(completed, total):
    if total<=0: return 0.0
    return round2(100*clamp(completed,0,total)/total)

def mastery_level(pct):
    pct=float(pct)
    if pct>=90: return "expert"
    if pct>=85: return "mastery"
    if pct>=70: return "proficient"
    if pct>=60: return "developing"
    if pct>0: return "beginning"
    return "not_started"

def streak_days(dates):
    days=sorted({parse_date(d) for d in dates})
    if not days: return 0
    best=current=1
    for prev,cur in zip(days,days[1:]):
        current=current+1 if cur-prev==timedelta(days=1) else 1
        best=max(best,current)
    return best

def current_streak(dates, today=None):
    days={parse_date(d) for d in dates}
    if not days: return 0
    cursor=parse_date(today) if today else max(days)
    if cursor not in days and cursor-timedelta(days=1) in days:
        cursor=cursor-timedelta(days=1)
    streak=0
    while cursor in days:
        streak+=1; cursor-=timedelta(days=1)
    return streak

class ProgressService:
    def __init__(self, repo): self.repo=repo
    def completed_units(self, learner_id, course_id):
        self.repo.get_learner(learner_id); self.repo.get_course(course_id)
        return {e.unit_id for e in self.repo.events
                if e.learner_id==learner_id and e.course_id==course_id
                and e.kind=="unit_complete" and e.unit_id}
    def course_progress(self, learner_id, course_id):
        units=[u for u in self.repo.units.values() if u.course_id==course_id]
        done=self.completed_units(learner_id,course_id)
        done_count=len([u for u in units if u.id in done])
        return {"learner_id":learner_id,"course_id":course_id,
                "completed_units":done_count,"total_units":len(units),
                "completion_pct":completion_rate(done_count,len(units)),
                "remaining_units":[u.id for u in sorted(units,key=lambda x:x.order)
                                   if u.id not in done]}
    def learner_streak(self, learner_id):
        self.repo.get_learner(learner_id)
        return streak_days([e.occurred_on for e in self.repo.events
                            if e.learner_id==learner_id])
