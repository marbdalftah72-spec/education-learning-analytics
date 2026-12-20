"""Deadlines and study-plan generation."""
from __future__ import annotations
from .errors import ValidationError
from .utils import parse_date, add_days

def days_until(deadline, today):
    return (parse_date(deadline)-parse_date(today)).days

def is_overdue(deadline, today):
    return days_until(deadline,today) < 0

def deadline_status(deadline, today):
    remaining=days_until(deadline,today)
    if remaining<0: return "overdue"
    if remaining==0: return "due_today"
    if remaining<=3: return "due_soon"
    return "scheduled"

def study_plan(total_minutes, days, start_on):
    if int(total_minutes)<=0: raise ValidationError("total_minutes must be positive")
    if int(days)<=0: raise ValidationError("days must be positive")
    total_minutes=int(total_minutes); days=int(days)
    base=total_minutes//days; remainder=total_minutes%days
    plan=[]
    for i in range(days):
        minutes=base+(1 if i<remainder else 0)
        plan.append({"date":add_days(start_on,i).isoformat(),"minutes":minutes,
                     "session":i+1})
    return plan

def weekly_schedule(units, minutes_per_day, start_on):
    """Pack ordered units (objects or dicts with title/minutes) into study days."""
    if int(minutes_per_day)<=0: raise ValidationError("minutes_per_day must be positive")
    schedule=[]; day_index=0; remaining=int(minutes_per_day); current=[]
    def flush():
        if current:
            schedule.append({"date":add_days(start_on,day_index).isoformat(),
                             "units":list(current)})
    for unit in units:
        title=unit["title"] if isinstance(unit,dict) else unit.title
        minutes=int(unit["minutes"] if isinstance(unit,dict) else unit.minutes)
        if minutes>remaining and current:
            flush(); day_index+=1; current=[]; remaining=int(minutes_per_day)
        current.append(title); remaining-=minutes
        if remaining<=0:
            flush(); day_index+=1; current=[]; remaining=int(minutes_per_day)
    flush()
    return schedule
