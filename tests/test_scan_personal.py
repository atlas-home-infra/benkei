"""review-personal-data の scan_personal.py の CLI テスト。実行: python3 -m unittest discover -s tests"""
import os
import subprocess
import sys
import tempfile
import unittest
import zipfile

SCRIPT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                      'plugins', 'benkei', 'library', 'review-personal-data', 'scripts', 'scan_personal.py')
EMAIL = 'taro' + '@corp.test'
OTHER = 'hanako' + '@corp.test'
MY_NUMBER = '123456789018'   # 検査用数字が正しい
CARD = '4111 1111 1111 1111'  # Luhn が正しい試験用の番号


class ScanPersonalTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = tmp.name

    def write(self, name, text):
        path = os.path.join(self.root, name)
        with open(path, 'w', encoding='utf-8', newline='') as f:
            f.write(text)
        return path

    def run_scan(self, *args, stdin=None):
        return subprocess.run([sys.executable, SCRIPT, *args], input=stdin, capture_output=True, text=True, encoding='utf-8')

    def test_reports_place_and_kind_without_value(self):  # AC1・AC2
        path = self.write('a.md', f'連絡先\n{EMAIL} / 090-1234-5678\n番号 {MY_NUMBER}\nカード {CARD}\n/home/taro/work\n〒100-0001\n')
        r = self.run_scan(self.root)
        self.assertEqual(r.returncode, 1)
        rel = path.replace(os.sep, '/')
        for line, kind in [(2, 'email'), (2, 'phone'), (3, 'my_number'), (4, 'card_number'), (5, 'home_path'), (6, 'postal_code')]:
            self.assertIn(f'{rel}:{line}: {kind}:', r.stdout)
        for value in (EMAIL, '090-1234-5678', MY_NUMBER, CARD, '/home/taro/', '100-0001'):
            self.assertNotIn(value, r.stdout)

    def test_invalid_check_digits_are_not_reported(self):
        self.write('a.md', '123456789017\n4111111111111112\n<path d="4 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1"/>\n')
        self.assertEqual(self.run_scan(self.root).stdout.strip(), '')

    def test_allowed_values_are_not_reported(self):  # AC3
        self.write('a.md', f'{EMAIL}\nuser' + '@example.com\n')
        allow = self.write('allow.txt', '*@corp.test\n')
        r = self.run_scan(os.path.join(self.root, 'a.md'), '--allow-file', allow)
        self.assertEqual((r.returncode, r.stdout.strip()), (0, ''))

    def test_mask_maps_same_value_to_same_placeholder(self):  # AC4
        path = self.write('a.md', f'{EMAIL}\n{OTHER}\n{EMAIL}\n')
        self.run_scan(path, '--mask')
        with open(path, encoding='utf-8') as f:
            lines = f.read().split('\n')
        self.assertEqual(lines[0], lines[2])
        self.assertNotEqual(lines[0], lines[1])
        self.assertEqual(self.run_scan(path).returncode, 0)  # 仮の値は再検出しない

    def test_stdin_mask_prints_masked_body(self):
        r = subprocess.run([sys.executable, SCRIPT, '--stdin', '--mask'], input=f'担当 {EMAIL}\r\n'.encode(), capture_output=True)
        self.assertEqual(r.stdout.decode(), '担当 user1' + '@example.com\r\n')

    def test_binary_and_mask_unsupported_files_are_unchecked(self):  # AC5
        with open(os.path.join(self.root, 'img.png'), 'wb') as f:
            f.write(b'\x89PNG\0\0')
        with zipfile.ZipFile(os.path.join(self.root, 'b.xlsx'), 'w') as z:
            z.writestr('xl/sharedStrings.xml', f'<sst><si><t>{EMAIL}</t></si></sst>')
        r = self.run_scan(self.root, '--mask')
        self.assertIn('b.xlsx!xl/sharedStrings.xml:1: email:', r.stdout)
        unchecked = r.stdout.split('未検査:')[1]
        self.assertIn('img.png', unchecked)
        self.assertIn('b.xlsx', unchecked)


if __name__ == '__main__':
    unittest.main()
