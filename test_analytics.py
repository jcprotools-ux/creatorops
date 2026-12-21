import unittest
from analytics import summarize

class AnalyticsTests(unittest.TestCase):
    def test_weighted_ctr(self):
        report = summarize([{"video_id":"a","impressions":"100","ctr_percent":"10","views":"50"},{"video_id":"b","impressions":"900","ctr_percent":"2","views":"100"}])
        self.assertAlmostEqual(report["weighted_ctr_percent"], 2.8)
        self.assertEqual(report["totals"]["views"], 150)
        self.assertEqual(report["top_by_views"][0]["video_id"], "b")
    def test_missing_metrics(self):
        report = summarize([{"video_id":"a"}])
        self.assertIsNone(report["totals"]["views"])
        self.assertIsNone(report["weighted_ctr_percent"])
    def test_invalid_metrics(self):
        for value in ("nan", "-1", "101"):
            with self.assertRaises(ValueError):
                summarize([{"video_id":"a","ctr_percent":value}])
    def test_duplicate(self):
        with self.assertRaises(ValueError):
            summarize([{"video_id":"a"},{"video_id":"a"}])
