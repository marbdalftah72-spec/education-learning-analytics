# API reference

`LearningAnalyticsAPI` is the single entry point. All methods return plain
dicts/lists/strings suitable for JSON encoding.

## Construction

- `LearningAnalyticsAPI()` — empty repository.
- `LearningAnalyticsAPI.demo()` — fictional demo dataset.
- `LearningAnalyticsAPI.from_file(path)` — load saved JSON.
- `LearningAnalyticsAPI(repo, settings)` — custom repository/`Settings`.

## Writing data

- `create_learner(id, name, email, cohort=..., joined_on=...)`
- `create_course(id, title, category=..., level=..., duration_hours=...)`
- `create_unit(id, course_id, title, order=..., minutes=...)`
- `create_assessment(id, course_id, title, max_score=..., weight=..., kind=...)`
- `enroll(learner_id, course_id, enrolled_on=...)`
- `record_submission(learner_id=..., assessment_id=..., score=..., submitted_on=...)`
- `record_event(learner_id=..., course_id=..., kind=..., minutes=..., occurred_on=..., unit_id=...)`

Invalid input raises `ValidationError`; unknown references raise
`NotFoundError`; duplicates raise `DuplicateError`.

## Reading insight

- `learner_dashboard(id, today=None)`, `course_dashboard(id)`,
  `platform_dashboard(today=None)`
- `learner_markdown(id)`, `platform_markdown()`
- `top_learners(limit=5, course_id=None)`
- `at_risk(threshold=45.0, today=None)`
- `recommend_courses(id, interests=None, limit=5)`
- `cohort_summaries()`, `search_courses(query)`, `counts()`

## Persistence and export

- `save(path)`, `export_json(path=None)`, `export_learners_csv(path=None)`
