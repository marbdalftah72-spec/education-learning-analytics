# Testing

The suite uses only `unittest` from the standard library:

```bash
python3 -m unittest discover -s tests -v
```

Coverage by file:

- `test_utils_validation.py` — statistics helpers, validation, settings.
- `test_models_storage.py` — record validation, duplicates, JSON round-trip.
- `test_services.py` — curriculum, enrollment lifecycle, API creation.
- `test_assessment_progress.py` — grading, rubrics, mastery, streaks.
- `test_analytics_risk.py` — statistics, cohorts, engagement, risk,
  recommendations.
- `test_reporting_cli.py` — reports, export, scheduling, CLI commands.

Demo data is deterministic, so tests assert exact counts and rankings
without fixtures or network access.
