# Architecture

The platform is layered so each subsystem can be tested in isolation:

1. **Foundation** — `errors`, `utils`, `validation`, `config`: typed
   failures, statistics/date helpers, input rules, and thresholds.
2. **Domain** — `models`: validated dataclasses (`Learner`, `Course`,
   `Unit`, `Assessment`, `Enrollment`, `Submission`, `LearningEvent`) with
   `to_dict`/`from_dict` round-trips.
3. **Persistence** — `storage.Repository`: in-memory collections, duplicate
   and referential checks, JSON save/load.
4. **Services** — `curriculum`, `enrollment`, `assessment`, `progress`,
   `engagement`: write paths and per-entity queries.
5. **Insight** — `analytics`, `cohorts`, `risk`, `recommendations`,
   `scheduling`: read-only computation over the repository.
6. **Presentation** — `reporting`, `export`: dict, Markdown, JSON, and CSV
   outputs.
7. **Interfaces** — `api.LearningAnalyticsAPI` (embeddable facade) and
   `cli` (argparse commands). `seed` supplies deterministic demo data.

Data flows one way: interfaces call services, services read/write the
repository, insight modules never mutate state. That keeps analytics
deterministic and makes every number reproducible from the saved JSON.
