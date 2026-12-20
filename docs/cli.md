# CLI reference

Run with `python3 -m education_analytics <command>` (or the installed
`education-analytics` script).

| Command | Purpose |
| --- | --- |
| `demo [--format markdown\|json]` | Platform report from demo data |
| `stats` | Demo platform counts as JSON |
| `report <learner_id> [--format ...]` | One learner's report (demo data) |
| `top [--limit N]` | Top learners in demo data |
| `seed <output.json>` | Write demo data to a JSON file |
| `analyze <input.json> [--format ...]` | Platform report for a saved file |

Exit code `0` means success; `2` means a domain error (for example an
unknown learner), with the message on stderr.
