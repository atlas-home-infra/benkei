"""scan-* の run_scan.py のテスト。scanner は起動せず、subprocess.run を差し替えて、
各 scanner の終了コードと出力の JSON から作る行を調べる。実行: python3 -m unittest discover -s tests"""
import contextlib
import importlib.util
import io
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPT = Path(__file__).resolve().parent.parent / 'plugins' / 'benkei' / 'shared' / 'scan' / 'run_scan.py'
spec = importlib.util.spec_from_file_location('run_scan', SCRIPT)
run_scan = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run_scan)

# 試験データは連結で組み立て、このリポジトリ自身を点検したときに検出されないようにする
SECRET = 'ghp_' + 'A' * 32 + 'Wxyz'


class ScanTestCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.calls = []

    def run_layer(self, layer, outputs, *extra, installed=True):
        """outputs: (tool, 引数の先頭) -> (終了コード, 出力の文字列か JSON)。main を実行して出力の行を返す。"""
        def fake_run(cmd, **kwargs):
            tool, args = cmd[0], cmd[1:]
            self.calls.append((tool, args))
            code, data = outputs.get((tool, args[0]), (0, {}))
            if isinstance(data, Exception):
                raise data
            flag = '--report-path' if '--report-path' in args else '--output'
            out = Path(args[args.index(flag) + 1])
            out.write_text(data if isinstance(data, str) else json.dumps(data), encoding='utf-8')
            return subprocess.CompletedProcess(cmd, code)
        buf = io.StringIO()
        with mock.patch.object(run_scan.shutil, 'which', return_value='/bin/x' if installed else None), \
                mock.patch.object(run_scan.subprocess, 'run', fake_run), contextlib.redirect_stdout(buf), \
                mock.patch.object(run_scan.sys.stdout, 'reconfigure', create=True):
            self.assertEqual(run_scan.main([layer, str(self.root), *extra]), 0)
        return [json.loads(line) for line in buf.getvalue().splitlines()]

    @staticmethod
    def states(lines):
        return [(d['aspect'], d['state'], d['reason']) for d in lines if d['type'] == 'status']

    @staticmethod
    def findings(lines):
        return [d for d in lines if d['type'] == 'finding']


class SourceTest(ScanTestCase):
    def test_worktree_and_history_with_relative_path_and_masked_secret(self):
        (self.root / '.git').mkdir()
        leak = {'RuleID': 'github-pat', 'StartLine': 3, 'Secret': SECRET, 'Commit': ''}
        lines = self.run_layer('source', {
            ('gitleaks', 'dir'): (1, [{**leak, 'File': str(self.root / 'app' / 'x.py')}]),
            ('gitleaks', 'git'): (1, [{**leak, 'File': 'app/x.py', 'Commit': '0123456789abcdef'}]),
            ('semgrep', 'scan'): (0, {'results': [], 'errors': []}),
        })
        self.assertEqual([c[1][0] for c in self.calls if c[0] == 'gitleaks'], ['dir', 'git'])
        self.assertEqual([s[1] for s in self.states(lines)], ['実行済', '実行済', '実行済'])
        found = self.findings(lines)
        self.assertEqual([f['file'] for f in found], [os.path.join('app', 'x.py')] * 2)
        self.assertEqual([f['secret'] for f in found], ['****Wxyz'] * 2)
        self.assertEqual(found[1]['commit'], '01234567')
        self.assertNotIn(SECRET, json.dumps(lines))

    def test_history_outside_git_is_reported_as_not_run(self):
        lines = self.run_layer('source', {})
        self.assertEqual([c[1][0] for c in self.calls if c[0] == 'gitleaks'], ['dir'])
        self.assertIn(('secret（履歴）', '未実行', '対象が git リポジトリの最上位ではない'), self.states(lines))

    def test_semgrep_result_and_partial(self):
        lines = self.run_layer('source', {('semgrep', 'scan'): (1, {
            'results': [{'check_id': 'sqli', 'path': str(self.root / 'app' / 'v.py'), 'start': {'line': 9},
                         'extra': {'severity': 'ERROR'}}],
            'errors': [{}],
            'paths': {'skipped': [{'path': 'big.py', 'reason': 'exceeded_size_limit'},
                                  {'path': 'x', 'reason': 'semgrepignore_patterns_match'}]},
        })})
        self.assertIn(('SAST', '一部', '解析エラー 1 件、読まなかったファイル 1 件'), self.states(lines))
        self.assertEqual([(f['rule'], f['file'], f['line'], f['severity']) for f in self.findings(lines)],
                         [('sqli', os.path.join('app', 'v.py'), 9, 'ERROR')])

    def test_exit_code_2_is_failure(self):
        lines = self.run_layer('source', {('gitleaks', 'dir'): (2, []), ('semgrep', 'scan'): (2, {})})
        self.assertEqual([s[1:] for s in self.states(lines)][1:], [('失敗', '終了コード 2')] * 2)

    def test_mask_keeps_tail_only_for_long_values(self):
        self.assertEqual(run_scan.mask('a' * 31), '****')
        self.assertEqual(run_scan.mask('a' * 28 + 'Wxyz'), '****Wxyz')


class DependencyTest(ScanTestCase):
    def osv(self, packages, code=1):
        return {('osv-scanner', 'scan'): (code, {'results': [{
            'source': {'path': str(self.root / 'requirements.txt')}, 'packages': packages}]})}

    def test_merges_aliases_and_lists_fixed_versions_of_this_package(self):
        (self.root / 'requirements.txt').write_text('django==3.2.0\n')
        affected = [
            {'package': {'name': 'django'}, 'ranges': [
                {'type': 'ECOSYSTEM', 'events': [{'introduced': '3.1'}, {'fixed': '3.1.13'},
                                                 {'introduced': '3.2'}, {'fixed': '3.2.5'}]},
                {'type': 'GIT', 'events': [{'introduced': '0'}, {'fixed': 'abc123'}]}]},
            {'package': {'name': 'other'}, 'ranges': [{'type': 'SEMVER', 'events': [{'fixed': '9.9.9'}]}]},
        ]
        lines = self.run_layer('dependency', self.osv([{
            'package': {'name': 'django', 'version': '3.2.0'},
            'vulnerabilities': [{'id': 'PYSEC-1', 'affected': affected}, {'id': 'GHSA-1', 'affected': affected},
                                {'id': 'GHSA-2', 'affected': []}],
            'groups': [{'ids': ['PYSEC-1', 'GHSA-1'], 'max_severity': '9.8'}, {'ids': ['GHSA-2']}],
        }]))
        self.assertEqual(self.states(lines)[0][1], '実行済')
        found = self.findings(lines)
        self.assertEqual([(f['rule'], f['severity'], f['fixed']) for f in found],
                         [('PYSEC-1,GHSA-1', '9.8', '3.1.13,3.2.5'), ('GHSA-2', '', '')])
        self.assertEqual(found[0]['file'], 'requirements.txt')

    def test_without_groups_reports_each_id(self):
        (self.root / 'requirements.txt').write_text('')
        lines = self.run_layer('dependency', self.osv(
            [{'package': {'name': 'm'}, 'vulnerabilities': [{'id': 'GO-1'}, {'id': 'GO-2'}]}], code=0))
        self.assertEqual([f['rule'] for f in self.findings(lines)], ['GO-1', 'GO-2'])

    def test_exit_code_2_is_failure(self):
        (self.root / 'requirements.txt').write_text('')
        lines = self.run_layer('dependency', self.osv([], code=2))
        self.assertEqual(self.states(lines)[0][1:], ('失敗', '終了コード 2'))

    def test_offline_downloads_database(self):
        (self.root / 'uv.lock').write_text('')
        lines = self.run_layer('dependency', self.osv([], code=0), '--offline')
        args = self.calls[0][1]
        self.assertIn('--offline', args)
        self.assertIn('--download-offline-databases', args)
        self.assertIn('推移的依存は調べていない', self.states(lines)[0][2])


class InfrastructureTest(ScanTestCase):
    def test_finding_and_ignore_file(self):
        (self.root / '.trivyignore').write_text('')
        (self.root / 'main.tf').write_text('')
        lines = self.run_layer('infrastructure', {('trivy', 'config'): (0, {'Results': [{
            'Target': str(self.root / 'main.tf'),
            'Misconfigurations': [{'ID': 'AVD-1', 'Severity': 'HIGH', 'Title': 't', 'CauseMetadata': {'StartLine': 4}}]}]})})
        self.assertEqual([s[1] for s in self.states(lines)], ['除外あり', '実行済'])
        self.assertEqual([(f['rule'], f['file'], f['line']) for f in self.findings(lines)], [('AVD-1', 'main.tf', 4)])

    def test_exit_code_1_is_failure(self):
        (self.root / 'main.tf').write_text('')
        lines = self.run_layer('infrastructure', {('trivy', 'config'): (1, {'Results': []})})
        self.assertEqual(self.states(lines)[0][1:], ('失敗', '終了コード 1'))


class ExecuteTest(ScanTestCase):
    """scanner の起動・出力の異常。"""

    def setUp(self):
        super().setUp()
        (self.root / 'main.tf').write_text('')

    def state(self, data, installed=True):
        lines = self.run_layer('infrastructure', {('trivy', 'config'): (0, data)}, installed=installed)
        return self.states(lines)[0][1:]

    def test_states(self):
        self.assertEqual(self.state({}, installed=False)[0], '未実行')
        self.assertEqual(self.state(subprocess.TimeoutExpired('trivy', 1)), ('失敗', '30 分で終わらなかった'))
        self.assertEqual(self.state(OSError()), ('失敗', '起動できなかった（OSError）'))
        self.assertEqual(self.state(''), ('失敗', '出力が空'))
        self.assertEqual(self.state('{'), ('失敗', '出力を UTF-8 の JSON として読めない'))

    def test_not_run_without_target_files(self):
        (self.root / 'main.tf').unlink()
        for layer, tool in (('dependency', 'osv-scanner'), ('infrastructure', 'trivy')):
            lines = self.run_layer(layer, {})
            self.assertEqual((lines[0]['tool'], lines[0]['state']), (tool, '未実行'))
        self.assertEqual(self.calls, [])


if __name__ == '__main__':
    unittest.main()
