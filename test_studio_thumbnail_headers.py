import csv
import io
import unittest
from studio_csv import normalize
from analytics import summarize
from recommendations import recommend

class StudioThumbnailHeadersTest(unittest.TestCase):
    def test_export_headers_and_total_row(self):
        source = io.StringIO("Content,Video title,Views,Watch time (hours),Thumbnail impressions,Thumbnail click-through rate (%)\nTotal,,30,2,1000,3\nexample,Example,20,1,500,2\n")
        rows = list(normalize(csv.DictReader(source)))
        self.assertEqual(len(rows), 1)
        report = summarize(rows)
        self.assertEqual(report["totals"]["impressions"], 500)
        self.assertEqual(report["weighted_ctr_percent"], 2)
        self.assertEqual(recommend(rows, 5, 100)[0]["hypothetical_additional_clicks"], 15)

if __name__ == "__main__":
    unittest.main()
