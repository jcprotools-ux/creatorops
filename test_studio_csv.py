import csv
import io
import unittest
from studio_csv import normalize
from analytics import summarize

class StudioTests(unittest.TestCase):
    def test_export(self):
        source = io.StringIO("Content,Video title,Views,Impressions click-through rate (%),Impressions,Watch time (hours)\nTotal,,100,5,1000,20\na,Example,100,5,1000,20\n")
        report = summarize(normalize(csv.DictReader(source)))
        self.assertEqual(report["videos"], 1)
        self.assertEqual(report["totals"]["views"], 100)
        self.assertEqual(report["weighted_ctr_percent"], 5)
    def test_bad_headers(self):
        with self.assertRaises(ValueError):
            list(normalize(csv.DictReader(io.StringIO("Date,Views\n2026-01-01,10\n"))))
