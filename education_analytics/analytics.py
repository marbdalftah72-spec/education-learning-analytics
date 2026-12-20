"""Descriptive analytics over scores, learners, and courses."""
from __future__ import annotations
from .assessment import AssessmentService
from .utils import mean, median, percentile, stdev, round2

def summary_stats(values):
    vals=[float(v) for v in values]
    if not vals:
        return {"count":0,"mean":0.0,"median":0.0,"min":0.0,"max":0.0,
                "stdev":0.0,"p25":0.0,"p75":0.0,"p90":0.0}
    return {"count":len(vals),"mean":round2(mean(vals)),"median":round2(median(vals)),
            "min":round2(min(vals)),"max":round2(max(vals)),
            "stdev":round2(stdev(vals)),"p25":round2(percentile(vals,25)),
            "p75":round2(percentile(vals,75)),"p90":round2(percentile(vals,90))}

def distribution(values):
    buckets={"0-59":0,"60-69":0,"70-79":0,"80-89":0,"90-100":0}
    for v in values:
        v=float(v)
        if v<60: buckets["0-59"]+=1
        elif v<70: buckets["60-69"]+=1
        elif v<80: buckets["70-79"]+=1
        elif v<90: buckets["80-89"]+=1
        else: buckets["90-100"]+=1
    return buckets

def percentile_rank(values, value):
    vals=list(values)
    if not vals: return 0.0
    below=sum(1 for v in vals if float(v)<float(value))
    equal=sum(1 for v in vals if float(v)==float(value))
    return round2(100*(below+0.5*equal)/len(vals))

class AnalyticsService:
    def __init__(self, repo):
        self.repo=repo; self.assessments=AssessmentService(repo)
    def all_percentages(self, course_id=None):
        out=[]
        for s in self.repo.submissions:
            a=self.repo.get_assessment(s.assessment_id)
            if course_id and a.course_id!=course_id: continue
            out.append(self.assessments.percentage(s))
        return out
    def course_stats(self, course_id):
        self.repo.get_course(course_id)
        vals=self.all_percentages(course_id)
        stats=summary_stats(vals); stats["course_id"]=course_id
        stats["distribution"]=distribution(vals)
        stats["pass_rate"]=round2(100*sum(1 for v in vals if v>=60)/len(vals)) if vals else 0.0
        return stats
    def learner_average(self, learner_id, course_id=None):
        return self.assessments.learner_average(learner_id, course_id)
    def ranked_learners(self, course_id=None):
        rows=[]
        for learner in self.repo.learners.values():
            subs=[s for s in self.repo.submissions if s.learner_id==learner.id]
            if course_id:
                subs=[s for s in subs
                      if self.repo.get_assessment(s.assessment_id).course_id==course_id]
            if not subs: continue
            rows.append({"learner_id":learner.id,"name":learner.name,
                         "average":self.learner_average(learner.id,course_id),
                         "submissions":len(subs)})
        return sorted(rows,key=lambda r:(-r["average"],r["learner_id"]))
    def top_learners(self, limit=5, course_id=None):
        return self.ranked_learners(course_id)[:max(0,int(limit))]
    def bottom_learners(self, limit=5, course_id=None):
        rows=self.ranked_learners(course_id)
        return list(reversed(rows[-max(0,int(limit)):])) if limit else []
    def score_trend(self, learner_id):
        rows=sorted(self.assessments.submissions_for_learner(learner_id),
                    key=lambda s:s.submitted_on)
        return [{"date":s.submitted_on,"assessment_id":s.assessment_id,
                 "percentage":self.assessments.percentage(s)} for s in rows]
    def improvement(self, learner_id):
        trend=self.score_trend(learner_id)
        if len(trend)<2: return 0.0
        half=max(1,len(trend)//2)
        early=mean([r["percentage"] for r in trend[:half]])
        late=mean([r["percentage"] for r in trend[half:]] or [trend[-1]["percentage"]])
        return round2(late-early)
