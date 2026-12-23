"""route-skill の search.py の並び順のテスト。実行: python3 -m unittest discover -s tests"""
import json
import os
import subprocess
import sys
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                      'plugins', 'benkei', 'skills', 'route-skill', 'scripts', 'search.py')


def search(*args):
    out = subprocess.run([sys.executable, SCRIPT, *args], capture_output=True, text=True, encoding='utf-8', check=True)
    return json.loads(out.stdout)


class SearchOrderTest(unittest.TestCase):
    def test_value_match_before_any(self):
        domains = [s['metadata']['domain'] for s in search('--capability', 'design', '--domain', 'infrastructure')]
        first_any = next(i for i, d in enumerate(domains) if 'any' in d)
        self.assertTrue(all('infrastructure' in d for d in domains[:first_any]))
        self.assertTrue(all('any' in d for d in domains[first_any:]))

    def test_query_score_ranks_first(self):
        hits = search('--capability', 'design', '--domain', 'infrastructure', '--query', 'verify-workflow')
        self.assertEqual(hits[0]['name'], 'verify-workflow')


if __name__ == '__main__':
    unittest.main()
