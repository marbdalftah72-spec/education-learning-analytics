"""Small numeric, date, and text helpers shared by every subsystem."""
from __future__ import annotations
import math, re
from datetime import date, timedelta
from .errors import ValidationError

def clamp(value, low=0.0, high=100.0):
    return max(low, min(high, float(value)))

def mean(values):
    vals=[float(v) for v in values]
    return sum(vals)/len(vals) if vals else 0.0

def median(values):
    vals=sorted(float(v) for v in values)
    if not vals: return 0.0
    mid=len(vals)//2
    return vals[mid] if len(vals)%2 else (vals[mid-1]+vals[mid])/2

def percentile(values, pct):
    if not 0 <= pct <= 100: raise ValidationError("percentile must be between 0 and 100")
    vals=sorted(float(v) for v in values)
    if not vals: return 0.0
    if len(vals)==1: return vals[0]
    rank=(pct/100)*(len(vals)-1)
    low=math.floor(rank); high=math.ceil(rank)
    if low==high: return vals[int(rank)]
    return vals[low]+(vals[high]-vals[low])*(rank-low)

def stdev(values):
    vals=[float(v) for v in values]
    if len(vals)<2: return 0.0
    m=mean(vals)
    return math.sqrt(sum((v-m)**2 for v in vals)/(len(vals)-1))

def weighted_mean(pairs):
    total_weight=sum(float(w) for _,w in pairs)
    if total_weight<=0: return 0.0
    return sum(float(v)*float(w) for v,w in pairs)/total_weight

def parse_date(value):
    if isinstance(value, date): return value
    try: return date.fromisoformat(str(value).strip())
    except ValueError as exc: raise ValidationError(f"invalid ISO date: {value!r}") from exc

def format_date(value):
    return parse_date(value).isoformat()

def add_days(value, days):
    return parse_date(value)+timedelta(days=int(days))

def slugify(text):
    slug=re.sub(r"[^a-z0-9]+","-",str(text).strip().lower()).strip("-")
    return slug or "item"

def chunked(items, size):
    if size<=0: raise ValidationError("chunk size must be positive")
    items=list(items)
    return [items[i:i+size] for i in range(0,len(items),size)]

def round2(value):
    return round(float(value)+1e-9,2)
