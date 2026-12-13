"""check_docs.py の CLI テスト。実行: python3 -m unittest discover -s tests"""
import os
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                      'plugins', 'benkei', 'library', 'write-docs', 'scripts', 'check_docs.py')
DOC = os.path.join('docs', 'a.md')
FIGURE = os.path.join('docs', 'f.mmd')


class CheckDocsTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = tmp.name
        os.mkdir(os.path.join(self.root, 'docs'))

    def write(self, path, text):
        with open(os.path.join(self.root, path), 'w', encoding='utf-8') as f:
            f.write(text)

    def run_check(self, *args):
        return subprocess.run(
            [sys.executable, SCRIPT, 'docs', *args], cwd=self.root,
            capture_output=True, encoding='utf-8',
            env={**os.environ, 'PYTHONIOENCODING': 'utf-8'})

    def write_all_problems(self):
        self.write(DOC, '[x](missing.md)\n#12\n')
        self.write(FIGURE, '')

    def test_line_numbers_match_original_file_after_fences(self):
        self.write(DOC, '# t\n\n```\n#99\n[x](in-fence.md)\n```\n\n[x](missing.md)\n'
                        '```sh\nls\n```\nsee #12\n')
        out = self.run_check().stdout.splitlines()
        self.assertIn(f'リンク切れ: {DOC}:8 -> missing.md', out)
        self.assertIn(f'Issue/PR番号: {DOC}:12: see #12', out)
        self.assertNotIn('#99', '\n'.join(out))
        self.assertNotIn('in-fence.md', '\n'.join(out))

    def test_issue_finding_shows_original_line(self):
        self.write(DOC, '`cmd` closes #12\n')
        out = self.run_check().stdout.splitlines()
        self.assertIn(f'Issue/PR番号: {DOC}:1: `cmd` closes #12', out)

    def test_each_check_can_be_skipped(self):
        self.write_all_problems()
        labels = {'links': 'リンク切れ: ', 'issues': 'Issue/PR番号: ',
                  'svg': '書き出し漏れ', 'readme': 'README.mdなし: '}
        for skipped in labels:
            with self.subTest(skipped=skipped):
                r = self.run_check('--skip', skipped)
                self.assertEqual(r.returncode, 1, r.stderr)
                for name, label in labels.items():
                    self.assertEqual(label in r.stdout, name != skipped, r.stdout)

    def test_multiple_and_repeated_skip(self):
        self.write_all_problems()
        for args in (['--skip', 'links', 'issues', 'svg', 'readme'],
                     ['--skip', 'links', 'issues', '--skip', 'svg', 'readme']):
            with self.subTest(args=args):
                r = self.run_check(*args)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_unknown_check_is_rejected(self):
        r = self.run_check('--skip', 'typo')
        self.assertEqual(r.returncode, 2)
        self.assertIn('typo', r.stderr)
        self.assertIn('readme', r.stderr)


if __name__ == '__main__':
    unittest.main()
