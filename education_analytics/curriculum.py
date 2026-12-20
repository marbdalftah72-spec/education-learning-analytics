"""Curriculum structure: courses, ordered units, and assessments."""
from __future__ import annotations
from .models import Course, Unit, Assessment

class CurriculumService:
    def __init__(self, repo): self.repo=repo
    def create_course(self, **kw): return self.repo.add_course(Course(**kw))
    def create_unit(self, **kw): return self.repo.add_unit(Unit(**kw))
    def create_assessment(self, **kw): return self.repo.add_assessment(Assessment(**kw))
    def units_for_course(self, course_id):
        self.repo.get_course(course_id)
        return sorted((u for u in self.repo.units.values() if u.course_id==course_id),
                      key=lambda u:(u.order,u.id))
    def assessments_for_course(self, course_id):
        self.repo.get_course(course_id)
        return [a for a in self.repo.assessments.values() if a.course_id==course_id]
    def total_minutes(self, course_id):
        return sum(u.minutes for u in self.units_for_course(course_id))
    def total_weight(self, course_id):
        return sum(a.weight for a in self.assessments_for_course(course_id))
    def outline(self, course_id):
        course=self.repo.get_course(course_id)
        return {"course":course.to_dict(),
                "units":[u.to_dict() for u in self.units_for_course(course_id)],
                "assessments":[a.to_dict() for a in self.assessments_for_course(course_id)],
                "total_minutes":self.total_minutes(course_id),
                "total_weight":self.total_weight(course_id)}
    def courses_by_category(self, category):
        return [c for c in self.repo.courses.values() if c.category==str(category).lower()]
    def courses_by_level(self, level):
        return [c for c in self.repo.courses.values() if c.level==str(level).lower()]
    def search_courses(self, query):
        q=str(query).strip().lower()
        if not q: return list(self.repo.courses.values())
        return [c for c in self.repo.courses.values()
                if q in c.title.lower() or q in c.category or q in c.id.lower()]
