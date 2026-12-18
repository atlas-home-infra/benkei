"""tools/build.py の check_actions のテスト。実行: python3 -m unittest discover -s tests"""
import importlib.util
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location('build', Path(__file__).resolve().parent.parent / 'tools' / 'build.py')
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)

SHA = 'a' * 40


class CheckActionsTest(unittest.TestCase):
    def check(self, text):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / 'ci.yml').write_text(text, encoding='utf-8')
            return build.check_actions(Path(d))

    def test_pinned_and_local_pass(self):
        self.assertEqual(self.check(
            f'      - uses: actions/checkout@{SHA} # v4.4.0\n'
            '        uses: ./.github/actions/local\n'
            f'      - uses: docker://alpine@sha256:{"b" * 64}\n'), [])

    def test_tag_branch_and_short_sha_fail(self):
        errors = self.check('      - uses: actions/checkout@v4\n'
                            '        uses: owner/repo/path@main\n'
                            f'      - uses: actions/setup-node@{SHA[:7]}\n'
                            '      - uses: docker://alpine:3\n')
        self.assertEqual([e.split(': ')[0] for e in errors],
                         ['.github/workflows/ci.yml:1', '.github/workflows/ci.yml:2',
                          '.github/workflows/ci.yml:3', '.github/workflows/ci.yml:4'])


if __name__ == '__main__':
    unittest.main()
