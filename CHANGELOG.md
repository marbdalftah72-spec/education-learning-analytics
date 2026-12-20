# Changelog

## 0.1.0 — 2026-12-20

- Initial release of Build your own dataset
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
```: source, tests, docs and examples (Python standard library only).
