"""scan-* の run_scan.py のテスト。scanner は起動せず、出力の JSON を差し替えて解釈を調べる。
実行: python3 -m unittest discover -s tests"""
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


class RunScanTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.calls = []

    def run_layer(self, layer, outputs, *extra):
        """outputs: (tool, 引数の先頭) -> scanner の JSON。execute を差し替えて main を実行し、出力の行を返す。"""
        def fake(layer_, aspect, tool, args, out, ok, env=None, note='', partial=lambda d: ''):
            self.calls.append((tool, args))
            data = outputs.get((tool, args[0]))
            run_scan.emit(type='status', layer=layer_, aspect=aspect, tool=tool, state='実行済', reason=note)
            return data
        buf = io.StringIO()
        with mock.patch.object(run_scan, 'execute', fake), contextlib.redirect_stdout(buf), \
                mock.patch.object(run_scan.sys.stdout, 'reconfigure', create=True):
            code = run_scan.main([layer, str(self.root), *extra])
        self.assertEqual(code, 0)
        return [json.loads(line) for line in buf.getvalue().splitlines()]

    def findings(self, lines):
        return [d for d in lines if d['type'] == 'finding']

    def test_source_scans_worktree_and_history_with_relative_path_and_masked_secret(self):
        (self.root / '.git').mkdir()
        leak = {'RuleID': 'github-pat', 'StartLine': 3, 'Secret': SECRET, 'Commit': ''}
        lines = self.run_layer('source', {
            ('gitleaks', 'dir'): [{**leak, 'File': str(self.root / 'app' / 'x.py')}],
            ('gitleaks', 'git'): [{**leak, 'File': 'app/x.py', 'Commit': '0123456789abcdef'}],
            ('semgrep', 'scan'): {'results': []},
        })
        self.assertEqual([c[1][0] for c in self.calls if c[0] == 'gitleaks'], ['dir', 'git'])
        found = self.findings(lines)
        self.assertEqual([f['file'] for f in found], [os.path.join('app', 'x.py'), os.path.join('app', 'x.py')])
        self.assertEqual([f['secret'] for f in found], ['****Wxyz', '****Wxyz'])
        self.assertEqual(found[1]['commit'], '01234567')
        self.assertNotIn(SECRET, json.dumps(lines))

    def test_source_skips_history_outside_git(self):
        self.run_layer('source', {})
        self.assertEqual([c[1][0] for c in self.calls if c[0] == 'gitleaks'], ['dir'])

    def test_short_secret_is_fully_hidden(self):
        self.assertEqual(run_scan.mask('abcd1234'), '****')

    def test_dependency_merges_aliases_and_lists_every_fixed_version(self):
        (self.root / 'requirements.txt').write_text('django==3.2.0\n')
        affected = [{'ranges': [{'events': [{'introduced': '3.1'}, {'fixed': '3.1.13'},
                                            {'introduced': '3.2'}, {'fixed': '3.2.5'}]}]}]
        lines = self.run_layer('dependency', {('osv-scanner', 'scan'): {'results': [{
            'source': {'path': str(self.root / 'requirements.txt')},
            'packages': [{
                'package': {'name': 'django', 'version': '3.2.0'},
                'vulnerabilities': [{'id': 'PYSEC-1', 'affected': affected}, {'id': 'GHSA-1', 'affected': affected},
                                    {'id': 'GHSA-2', 'affected': []}],
                'groups': [{'ids': ['PYSEC-1', 'GHSA-1'], 'max_severity': '9.8'}, {'ids': ['GHSA-2']}],
            }],
        }]}})
        found = self.findings(lines)
        self.assertEqual([(f['rule'], f['severity'], f['fixed']) for f in found],
                         [('PYSEC-1,GHSA-1', '9.8', '3.1.13,3.2.5'), ('GHSA-2', '', '')])
        self.assertEqual(found[0]['file'], 'requirements.txt')

    def test_dependency_without_groups_reports_each_id(self):
        (self.root / 'go.sum').write_text('')
        lines = self.run_layer('dependency', {('osv-scanner', 'scan'): {'results': [{
            'source': {'path': str(self.root / 'go.sum')},
            'packages': [{'package': {'name': 'm'}, 'vulnerabilities': [{'id': 'GO-1'}, {'id': 'GO-2'}]}],
        }]}})
        self.assertEqual([f['rule'] for f in self.findings(lines)], ['GO-1', 'GO-2'])

    def test_dependency_offline_downloads_database(self):
        (self.root / 'uv.lock').write_text('')
        lines = self.run_layer('dependency', {}, '--offline')
        args = self.calls[0][1]
        self.assertIn('--offline', args)
        self.assertIn('--download-offline-databases', args)
        self.assertIn('推移的依存は調べていない', lines[0]['reason'])

    def test_missing_target_files_are_not_run(self):
        for layer, tool in (('dependency', 'osv-scanner'), ('infrastructure', 'trivy')):
            lines = self.run_layer(layer, {})
            self.assertEqual((lines[0]['tool'], lines[0]['state']), (tool, '未実行'))
        self.assertEqual(self.calls, [])

    def test_ignore_file_is_reported(self):
        (self.root / '.trivyignore').write_text('')
        (self.root / 'main.tf').write_text('')
        lines = self.run_layer('infrastructure', {('trivy', 'config'): {'Results': [{
            'Target': 'main.tf', 'Misconfigurations': [{'ID': 'AVD-1', 'Severity': 'HIGH', 'Title': 't',
                                                        'CauseMetadata': {'StartLine': 4}}]}]}})
        self.assertEqual(lines[0]['state'], '除外あり')
        self.assertEqual([(f['rule'], f['line']) for f in self.findings(lines)], [('AVD-1', 4)])


class ExecuteTest(unittest.TestCase):
    """scanner の終了状況ごとの実行状況。"""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name) / 'out.json'

    def status(self, returncode=0, output=None, exc=None, which='/bin/tool', partial=lambda d: ''):
        def fake_run(*a, **k):
            if exc:
                raise exc
            if output is not None:
                self.out.write_text(output, encoding='utf-8')
            return subprocess.CompletedProcess(a, returncode)
        buf = io.StringIO()
        with mock.patch.object(run_scan.shutil, 'which', return_value=which), \
                mock.patch.object(run_scan.subprocess, 'run', fake_run), contextlib.redirect_stdout(buf):
            data = run_scan.execute('source', 'SAST', 'tool', [], self.out, (0, 1), partial=partial)
        line = json.loads(buf.getvalue())
        return line['state'], line['reason'], data

    def test_states(self):
        self.assertEqual(self.status(which=None)[0], '未実行')
        self.assertEqual(self.status(exc=subprocess.TimeoutExpired('tool', 1))[0], '失敗')
        self.assertEqual(self.status(returncode=2, output='{}')[:2], ('失敗', '終了コード 2'))
        self.assertEqual(self.status(returncode=1, output='')[:2], ('失敗', '出力が空'))
        self.assertEqual(self.status(returncode=1, output='{"a": 1}'), ('実行済', '', {'a': 1}))
        self.assertEqual(self.status(output='{"errors": [1]}', partial=lambda d: 'エラー')[:2], ('一部', 'エラー'))


if __name__ == '__main__':
    unittest.main()
