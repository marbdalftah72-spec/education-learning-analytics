import pathlib, sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))

import json, tempfile, unittest
from pathlib import Path
from education_analytics import build_demo_repository, Repository
from education_analytics.models import Learner, Course, Unit
from education_analytics.errors import DuplicateError, NotFoundError, ValidationError

class TestModelsStorage(unittest.TestCase):
    def setUp(self): self.repo=build_demo_repository()
    def test_demo_counts(self):
        c=self.repo.counts(); self.assertEqual(c["learners"],6); self.assertEqual(c["courses"],4)
    def test_learner_roundtrip(self):
        l=Learner("L9","Test Person","t@example.test","c1","2026-01-01")
        self.assertEqual(Learner.from_dict(l.to_dict()),l)
    def test_bad_email_rejected(self):
        with self.assertRaises(ValidationError): Learner("L9","X","bad")
    def test_bad_level_rejected(self):
        with self.assertRaises(ValidationError): Course("C1","T",level="expert-plus")
    def test_duplicate_learner(self):
        with self.assertRaises(DuplicateError):
            self.repo.add_learner(Learner("L001","Copy","copy@example.test"))
    def test_duplicate_email(self):
        with self.assertRaises(DuplicateError):
            self.repo.add_learner(Learner("L999","Copy","amina@example.test"))
    def test_missing_course(self):
        with self.assertRaises(NotFoundError): self.repo.get_course("NOPE")
    def test_unit_needs_course(self):
        with self.assertRaises(NotFoundError): self.repo.add_unit(Unit("U1","NOPE","T"))
    def test_dict_roundtrip(self):
        clone=Repository.from_dict(self.repo.to_dict())
        self.assertEqual(clone.counts(),self.repo.counts())
    def test_save_load(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"data.json"; self.repo.save(path)
            self.assertEqual(Repository.load(path).counts(),self.repo.counts())
            self.assertIn("learners",json.loads(path.read_text()))
    def test_load_missing(self):
        with self.assertRaises(Exception): Repository.load("/tmp/does-not-exist-xyz.json")

if __name__=="__main__": unittest.main()
