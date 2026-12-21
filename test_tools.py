import unittest
from link_audit import scan, matches
from snapshot import snapshot, compare

class LinkTests(unittest.TestCase):
    def test_domain_boundary(self):
        self.assertTrue(matches("https://shop.example.com/a", "example.com"))
        self.assertFalse(matches("https://notexample.com/a", "example.com"))
        self.assertFalse(matches("https://example.com.evil.test/a", "example.com"))

    def test_scan(self):
        rows = [{"video_id": "a", "description": "Visit https://example.com/shop."}]
        self.assertEqual(scan(rows, ["example.com"])[0]["url"], "https://example.com/shop")

class SnapshotTests(unittest.TestCase):
    def test_compare(self):
        before = snapshot([{"video_id": "a", "title": "Old"}, {"video_id": "b"}])
        after = snapshot([{"video_id": "a", "title": "New"}, {"video_id": "c"}])
        self.assertEqual(compare(before, after), {"added": ["c"], "removed": ["b"], "changed": {"a": ["title"]}})

    def test_duplicate_ids(self):
        with self.assertRaises(ValueError):
            snapshot([{"video_id": "a"}, {"video_id": "a"}])

if __name__ == "__main__":
    unittest.main()
