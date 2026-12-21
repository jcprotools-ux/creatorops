import unittest
from creatorops import audit

class AuditTests(unittest.TestCase):
    def test_duplicate_titles(self):
        result = audit([{'title':'Test','description':'A'}, {'title':'test','description':'B'}])
        self.assertEqual(result['videos'], 2)
        self.assertTrue(all('duplicate_title' in f['issues'] for f in result['findings']))

    def test_missing_fields(self):
        self.assertEqual(audit([{}])['findings'][0]['issues'], ['missing_title','missing_description'])

    def test_limits_and_links(self):
        result = audit([{'title':'a'*101,'description':'https://example.com '+ 'x'*5000}])
        finding = result['findings'][0]
        self.assertIn('title_over_100_characters', finding['issues'])
        self.assertIn('description_over_5000_characters', finding['issues'])
        self.assertEqual(finding['links'], ['https://example.com'])

if __name__ == '__main__':
    unittest.main()
