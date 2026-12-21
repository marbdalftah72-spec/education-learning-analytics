# Education Learning Analytics

A runnable learning-analytics toolkit written in **Python 3.10+
standard library only** — no third-party packages, no network calls, no
external services. It models learners, courses, curriculum units,
assessments, enrollments, submissions, and engagement events, then computes
progress, mastery, cohort comparisons, early-warning risk scores, course
recommendations, study plans, and Markdown/JSON/CSV reports.

## Why this exists

Course teams usually juggle spreadsheets for marks, completion, and
engagement. This project puts those signals in one validated, testable core
that can be embedded as a library, driven from a CLI, or used as the
analytics engine behind a future web dashboard.

## Features

- **Domain model** — learners, courses, ordered units, weighted
  assessments, enrollments with a lifecycle (active / paused / completed /
  dropped), submissions, and typed learning events, all validated on
  creation with typed errors (`ValidationError`, `NotFoundError`,
  `DuplicateError`, `PersistenceError`).
- **Curriculum** — course outlines, total minutes, assessment weights,
  category/level filters, and text search.
- **Assessment & grading** — normalized percentages, weighted averages,
  grade letters, pass checks, rubric scoring, best attempts, missing-work
  detection, and plain-language feedback.
- **Progress** — per-course completion from unit-completion events,
  remaining units, mastery levels, and study streaks.
- **Engagement** — minutes, active days, event-kind counts, weekly buckets,
  recency, and a blended engagement score.
- **Analytics** — mean/median/percentiles/stdev, score distributions, pass
  rates, percentile rank, ranked/top/bottom learners, score trends, and
  improvement over time.
- **Cohorts** — cohort summaries, retention rates, and side-by-side
  comparison.
- **Early warning** — a transparent risk score blending marks, engagement,
  and inactivity, with intervention suggestions per risk level.
- **Recommendations** — interest-aware course suggestions, next-unit lookup,
  and study tips by mastery level.
- **Scheduling** — deadline status and balanced study-plan generation.
- **Reporting & export** — learner/course/overall reports as dicts,
  Markdown, JSON, and CSV; full JSON persistence with save/load round-trips.
- **API-like facade** — `LearningAnalyticsAPI` exposes every subsystem with
  plain dict/list results that are ready for JSON encoding.
- **CLI** — `demo`, `stats`, `report`, `top`, `seed`, and `analyze`
  commands.
- **Deterministic demo data** — fictional learners and courses so every
  command works immediately, offline.

## Quick start

```bash
cd education-learning-analytics

# Overall report from the built-in demo data
python3 -m education_analytics demo

# Counts as JSON
python3 -m education_analytics stats

# One learner, as Markdown or JSON
python3 -m education_analytics report L001
python3 -m education_analytics report L001 --format json

# Top learners
python3 -m education_analytics top --limit 3

# Persist demo data, then analyze the saved file
python3 -m education_analytics seed /tmp/demo.json
python3 -m education_analytics analyze /tmp/demo.json

# Example script
python3 examples/demo.py
```

## Library usage

```python
from education_analytics import LearningAnalyticsAPI

api = LearningAnalyticsAPI.demo()
print(api.counts())
print(api.top_learners(3))
print(api.at_risk(today="2026-04-01"))
print(api.learner_markdown("L001"))

# Build your own dataset
api = LearningAnalyticsAPI()
api.create_learner(id="L1", name="Amina Adel", email="amina@example.test",
                   cohort="2026-spring", joined_on="2026-01-05")
api.create_course(id="PY101", title="Python Foundations",
                  category="programming", level="beginner", duration_hours=12)
api.create_unit(id="PY101-U1", course_id="PY101", title="Variables",
                order=1, minutes=45)
api.create_assessment(id="PY101-Q1", course_id="PY101", title="Quiz 1",
                      max_score=100, weight=1, kind="quiz")
api.enroll("L1", "PY101", "2026-01-10")
api.record_submission(learner_id="L1", assessment_id="PY101-Q1", score=92,
                      submitted_on="2026-02-01")
api.record_event(learner_id="L1", course_id="PY101", kind="unit_complete",
                 minutes=45, occurred_on="2026-01-12", unit_id="PY101-U1")
print(api.learner_dashboard("L1"))
api.save("/tmp/my-data.json")
```

## Project layout

```text
education_analytics/
  __init__.py       public exports and version
  __main__.py       python -m education_analytics
  api.py            LearningAnalyticsAPI facade
  cli.py            argparse command-line interface
  models.py         validated dataclass domain records
  validation.py     email/id/score/date/choice validation
  config.py         Settings thresholds
  errors.py         typed exception hierarchy
  utils.py          statistics, date, and text helpers
  storage.py        in-memory Repository + JSON persistence
  curriculum.py     courses, units, assessments, search
  enrollment.py     enrollment lifecycle
  assessment.py     grading, rubrics, weighted marks
  progress.py       completion, mastery, streaks
  engagement.py     events, minutes, engagement score
  analytics.py      descriptive statistics and rankings
  cohorts.py        cohort summaries and retention
  risk.py           early-warning scoring and interventions
  recommendations.py course / next-unit / study-tip suggestions
  scheduling.py     deadlines and study plans
  reporting.py      dict / Markdown / CSV reports
  export.py         JSON and CSV import/export
  seed.py           deterministic fictional demo data
docs/               architecture, API, CLI, data model, testing guides
examples/demo.py    runnable example
tests/              unittest suite (standard library only)
```

## Running tests

```bash
python3 -m unittest discover -s tests -v
```

## Design notes

- Every record validates itself at construction; services add cross-record
  checks (for example, a submission score cannot exceed its assessment's
  maximum, and duplicate learner emails are rejected).
- Analytics are pure functions over the repository, so results are
  deterministic and easy to unit-test.
- Persistence is plain JSON with sorted keys — diff-friendly and portable.
- Risk scoring is intentionally transparent: 50% marks, 30% engagement,
  20% inactivity. Tune thresholds through `Settings`.

## Documentation

- [Architecture](docs/architecture.md)
- [API reference](docs/api.md)
- [CLI reference](docs/cli.md)
- [Data model](docs/data_model.md)
- [Testing](docs/testing.md)

## Author

Ammar Abdel Fattah (عمار عبد الفتاح) — AI Engineer

## License

MIT — see [LICENSE](LICENSE).


---

## 🖼️ Project Snapshot

![Learning Analytics cover](https://capsule-render.vercel.app/api?type=waving&color=0:355c7d,50:6c5b7b,100:c06c84&height=160&section=header&text=Learning%20Analytics&fontSize=38&fontColor=ffffff&animation=fadeIn)

![Learning Analytics repository card](https://github-readme-stats.vercel.app/api/pin/?username=marbdalftah72-spec&repo=education-learning-analytics&theme=tokyonight&hide_border=true)

[🌐 Portfolio](https://marbdalftah72-spec.github.io/portfolio/) · [🐙 GitHub Profile](https://github.com/marbdalftah72-spec)
