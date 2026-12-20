import pathlib, sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))

import unittest
from education_analytics.utils import mean, median, percentile, stdev, weighted_mean, slugify, chunked, clamp, parse_date
from education_analytics.validation import validate_email, validate_id, validate_score, validate_percentage
from education_analytics.errors import ValidationError
from education_analytics.config import Settings

class TestUtils(unittest.TestCase):
    def test_mean(self): self.assertEqual(mean([2,4,6]),4)
    def test_mean_empty(self): self.assertEqual(mean([]),0.0)
    def test_median_odd(self): self.assertEqual(median([3,1,2]),2)
    def test_median_even(self): self.assertEqual(median([1,2,3,4]),2.5)
    def test_percentile(self): self.assertEqual(percentile([0,100],50),50)
    def test_percentile_bad(self):
        with self.assertRaises(ValidationError): percentile([1],101)
    def test_stdev_single(self): self.assertEqual(stdev([5]),0.0)
    def test_weighted_mean(self): self.assertEqual(weighted_mean([(100,1),(50,1)]),75)
    def test_slugify(self): self.assertEqual(slugify("Data Analysis!"),"data-analysis")
    def test_chunked(self): self.assertEqual(chunked([1,2,3],2),[[1,2],[3]])
    def test_clamp(self): self.assertEqual(clamp(150),100)
    def test_parse_date_bad(self):
        with self.assertRaises(ValidationError): parse_date("not-a-date")

class TestValidation(unittest.TestCase):
    def test_email_ok(self): self.assertEqual(validate_email("A@Example.Test"),"a@example.test")
    def test_email_bad(self):
        with self.assertRaises(ValidationError): validate_email("nope")
    def test_id_bad(self):
        with self.assertRaises(ValidationError): validate_id("bad id!")
    def test_score_range(self):
        with self.assertRaises(ValidationError): validate_score(120,100)
    def test_percentage(self): self.assertEqual(validate_percentage(55),55.0)
    def test_settings_roundtrip(self):
        s=Settings(passing_score=50); self.assertEqual(Settings.from_dict(s.to_dict()).passing_score,50)
    def test_settings_mastery_below_passing(self):
        with self.assertRaises(ValueError): Settings(passing_score=90,mastery_score=80)

if __name__=="__main__": unittest.main()
