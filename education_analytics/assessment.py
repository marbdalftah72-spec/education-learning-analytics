"""Grading, weighted marks, rubrics, and submission recording."""
from __future__ import annotations
from .errors import ValidationError
from .models import Submission
from .utils import clamp, weighted_mean, round2
from .validation import validate_score, validate_percentage

def grade_letter(pct):
    pct=validate_percentage(pct)
    if pct>=90: return "A"
    if pct>=80: return "B"
    if pct>=70: return "C"
    if pct>=60: return "D"
    return "F"

def is_passing(pct, passing=60.0):
    return validate_percentage(pct) >= float(passing)

def normalized_score(score, max_score):
    return round2(100*validate_score(score,max_score)/float(max_score))

def rubric_score(criteria):
    """criteria: iterable of (earned, maximum, weight) triples -> percentage."""
    pairs=[]
    for earned, maximum, weight in criteria:
        pairs.append((normalized_score(earned,maximum), float(weight)))
    if not pairs: raise ValidationError("rubric needs at least one criterion")
    return round2(weighted_mean(pairs))

def feedback_for(pct):
    pct=validate_percentage(pct)
    if pct>=90: return "Excellent mastery; consider extension material."
    if pct>=80: return "Strong work; review the few missed ideas."
    if pct>=70: return "Solid progress; targeted practice will help."
    if pct>=60: return "Passing; revisit core concepts before moving on."
    return "Below passing; revisit the unit and retry with support."

class AssessmentService:
    def __init__(self, repo, settings=None):
        self.repo=repo; self.settings=settings
    def record_submission(self, learner_id, assessment_id, score,
                          submitted_on="2026-01-01", attempts=1):
        assessment=self.repo.get_assessment(assessment_id)
        validate_score(score, assessment.max_score)
        return self.repo.add_submission(
            Submission(learner_id,assessment_id,float(score),submitted_on,attempts))
    def submissions_for_learner(self, learner_id):
        self.repo.get_learner(learner_id)
        return [s for s in self.repo.submissions if s.learner_id==learner_id]
    def submissions_for_assessment(self, assessment_id):
        self.repo.get_assessment(assessment_id)
        return [s for s in self.repo.submissions if s.assessment_id==assessment_id]
    def percentage(self, submission):
        a=self.repo.get_assessment(submission.assessment_id)
        return normalized_score(submission.score, a.max_score)
    def learner_average(self, learner_id, course_id=None):
        pairs=[]
        for s in self.submissions_for_learner(learner_id):
            a=self.repo.get_assessment(s.assessment_id)
            if course_id and a.course_id!=course_id: continue
            pairs.append((self.percentage(s), a.weight))
        return round2(weighted_mean(pairs)) if pairs else 0.0
    def best_percentage(self, learner_id, assessment_id):
        vals=[self.percentage(s) for s in self.submissions_for_learner(learner_id)
              if s.assessment_id==assessment_id]
        return max(vals) if vals else 0.0
    def missing_assessments(self, learner_id, course_id):
        done={s.assessment_id for s in self.submissions_for_learner(learner_id)}
        return [a for a in self.repo.assessments.values()
                if a.course_id==course_id and a.id not in done]
