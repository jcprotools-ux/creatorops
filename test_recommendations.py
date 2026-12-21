import unittest
from recommendations import recommend

class RecommendationTests(unittest.TestCase):
    def test_rank(self):
        rows = [{"video_id":"a","impressions":10000,"ctr_percent":3},
                {"video_id":"b","impressions":2000,"ctr_percent":1},
                {"video_id":"c","impressions":100,"ctr_percent":1},
                {"video_id":"d","impressions":10000,"ctr_percent":6},
                {"video_id":"e","impressions":10000}]
        result = recommend(rows)
        self.assertEqual([r["video_id"] for r in result], ["a","b"])
        self.assertEqual(result[0]["hypothetical_additional_clicks"], 200)
    def test_custom_threshold(self):
        self.assertEqual(recommend([{"video_id":"a","impressions":2000,"ctr_percent":3}], target_ctr=3), [])
    def test_invalid(self):
        with self.assertRaises(ValueError):
            recommend([], target_ctr=float("nan"))
        with self.assertRaises(ValueError):
            recommend([{"video_id":"a","ctr_percent":101}])
