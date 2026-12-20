"""Import and export helpers (JSON and CSV text)."""
from __future__ import annotations
import csv, io, json
from pathlib import Path
from .errors import PersistenceError
from .reporting import learners_csv
from .storage import Repository

def export_json(repo, path=None):
    text=json.dumps(repo.to_dict(),indent=2,sort_keys=True)
    if path:
        try: Path(path).write_text(text,encoding="utf-8")
        except OSError as exc: raise PersistenceError(str(exc)) from exc
    return text

def import_json(text_or_path):
    raw=str(text_or_path)
    try:
        if raw.lstrip().startswith("{"):
            text=raw
        else:
            candidate=Path(raw)
            text=candidate.read_text(encoding="utf-8") if candidate.exists() else raw
        return Repository.from_dict(json.loads(text))
    except (OSError,json.JSONDecodeError) as exc:
        raise PersistenceError(str(exc)) from exc

def export_learners_csv(repo, path=None):
    text=learners_csv(repo)
    if path: Path(path).write_text(text,encoding="utf-8")
    return text

def submissions_csv(repo):
    buf=io.StringIO(); writer=csv.writer(buf)
    writer.writerow(["learner_id","assessment_id","score","submitted_on","attempts"])
    for s in repo.submissions:
        writer.writerow([s.learner_id,s.assessment_id,s.score,s.submitted_on,s.attempts])
    return buf.getvalue()
