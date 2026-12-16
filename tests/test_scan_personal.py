"""review-personal-data の scan_personal.py の CLI テスト。実行: python3 -m unittest discover -s tests"""
import os
import stat
import subprocess
import sys
import tempfile
import unittest
import zipfile

SCRIPT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                      'plugins', 'benkei', 'library', 'review-personal-data', 'scripts', 'scan_personal.py')
# 試験データは連結で組み立て、このリポジトリ自身を点検したときに検出されないようにする
EMAIL = 'taro' + '@corp.test'
OTHER = 'hanako' + '@corp.test'
PHONE = '090-1234-' + '5678'
PHONE_INTL = '+81-90-1234-' + '5678'
POSTAL = '〒100-' + '0001'
HOME = '/home/' + 'taro/'
MY_NUMBER = '1234567890' + '18'   # 検査用数字が正しい
CARD = '4111 1111 ' + '1111 1111'  # Luhn が正しい試験用の番号
MY_NUMBER_R0 = '1000000000' + '80'  # 検算の余りが 0
MY_NUMBER_R1 = '1000000000' + '30'  # 検算の余りが 1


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

    def run_scan(self, *args, stdin=None, cwd=None):
        return subprocess.run([sys.executable, SCRIPT, *args], input=stdin, capture_output=True, text=True, encoding='utf-8', cwd=cwd)

    def run_stdin(self, data, *args):
        return subprocess.run([sys.executable, SCRIPT, '--stdin', *args], input=data, capture_output=True)

    def write_bytes(self, name, data):
        path = os.path.join(self.root, name)
        with open(path, 'wb') as f:
            f.write(data)
        return path

    def test_reports_place_and_kind_without_value(self):  # AC1・AC2
        path = self.write('a.md', f'連絡先\n{EMAIL} / {PHONE} / {PHONE_INTL}\n番号 {MY_NUMBER}\nカード {CARD}\n{HOME}work\n{POSTAL}\n')
        r = self.run_scan(self.root)
        self.assertEqual(r.returncode, 1)
        rel = path.replace(os.sep, '/')
        self.assertEqual(r.stdout.count(':2: phone:'), 2)
        for line, kind in [(2, 'email'), (2, 'phone'), (3, 'my_number'), (4, 'card_number'), (5, 'home_path'), (6, 'postal_code')]:
            self.assertIn(f'{rel}:{line}: {kind}:', r.stdout)
        for value in (EMAIL, PHONE, MY_NUMBER, CARD, HOME, POSTAL[1:]):
            self.assertNotIn(value, r.stdout)

    def test_invalid_check_digits_are_not_reported(self):
        self.write('a.md', '1234567890' + '17\n' + '4111111111' + '111112\n' + '<path d="4 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1"/>\n')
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


    def test_my_number_remainder_boundaries(self):
        r = self.run_scan(self.write('a.md', f'{MY_NUMBER_R0}\n{MY_NUMBER_R1}\n'))
        self.assertEqual(r.stdout.count('my_number'), 2)

    def test_false_positives_are_not_reported(self):
        for text in ['01-02-2024', 'icon@2x.png', 'git' + '@gitlab.com:group/repo.git', 'Taro' + '@Example.ORG', '/home/<user>/work', 'x\\n' + '@corp.test', 'C:\\\\Users\\\\<user>\\\\']:
            with self.subTest(text=text):
                r = self.run_stdin(text.encode())
                self.assertEqual((r.returncode, r.stdout), (0, b''))

    def test_value_after_escape_keeps_escape(self):
        masked = 'user1' + '@example.com'
        cases = [
            ('x\\n' + EMAIL + '\\t', 'x\\n' + masked + '\\t'),             # JSON の \n・\t
            ('\\u003c' + EMAIL + '\\u003e', '\\u003c' + masked + '\\u003e'),  # gh --json の < >
            ('DOMAIN\\' + OTHER, 'DOMAIN\\' + masked),  # エスケープでない \。\t と読める綴りはエスケープとみなす
            ('\\\\' + EMAIL, '\\\\' + masked),                             # \ 自体のエスケープ
        ]
        for text, expected in cases:
            with self.subTest(text=text):
                r = self.run_stdin(text.encode(), '--mask')
                self.assertEqual((r.returncode, r.stdout.decode()), (1, expected))

    def test_overlapping_kinds_are_masked_once(self):
        path = self.write('a.md', f'tel {PHONE}' + '@corp.test\n')
        r = self.run_scan(path, '--mask')
        self.assertEqual(r.stdout.count(':1: '), 1)
        with open(path, encoding='utf-8') as f:
            self.assertEqual(f.read(), 'tel user1' + '@example.com\n')

    def test_masked_values_of_every_kind_are_not_redetected(self):
        path = self.write('a.md', f'{EMAIL} {PHONE} {POSTAL} {MY_NUMBER} {CARD} {HOME} C:\\Users\\' + 'taro\\\r\n')
        self.assertEqual(len(self.run_scan(path, '--mask').stdout.splitlines()), 7)
        with open(path, 'rb') as f:
            self.assertTrue(f.read().endswith(b'\r\n'))
        r = self.run_scan(path)
        self.assertEqual((r.returncode, r.stdout.strip()), (0, ''))

    def test_home_path_notations_share_placeholder(self):
        r = self.run_stdin(('C:\\\\Users\\\\' + 'taro\\\\x C:\\Users\\' + 'taro\\x C:/Users/' + f'taro/x {HOME}x\n').encode(), '--mask')
        self.assertEqual(r.stdout.decode(), 'C:\\\\Users\\\\<user1>\\\\x C:\\Users\\<user1>\\x C:/Users/<user1>/x /home/<user1>/x\n')

    def test_stdin_report_and_exit_code(self):  # 投稿前に止める根拠
        r = self.run_stdin(f'本文\n{EMAIL}\n'.encode())
        self.assertEqual(r.returncode, 1)
        self.assertIn('<stdin>:2: email:', r.stdout.decode())
        self.assertEqual(self.run_stdin('本文\n'.encode()).returncode, 0)

    def test_stdin_non_utf8(self):
        data = f'{EMAIL} '.encode() + '氏名'.encode('shift_jis')
        r = self.run_stdin(data)
        self.assertEqual(r.returncode, 1)
        self.assertIn('未検査', r.stderr.decode())
        self.assertEqual(self.run_stdin(data, '--mask').returncode, 2)

    def test_unreadable_files_are_unchecked_and_scan_continues(self):
        self.write_bytes('utf16.txt', EMAIL.encode('utf-16-le'))
        self.write_bytes('sjis.txt', '氏名'.encode('shift_jis'))
        self.write_bytes('broken.xlsx', b'not a zip')
        self.write('ok.md', EMAIL + '\n')
        r = self.run_scan(self.root, os.path.join(self.root, 'missing.md'))
        self.assertEqual(r.returncode, 1)
        self.assertIn('ok.md:1: email:', r.stdout)
        unchecked = r.stdout.split('未検査:')[1]
        for name, reason in [('utf16.txt', 'UTF-16'), ('sjis.txt', 'UTF-8 以外'), ('broken.xlsx', '読めない形式'), ('missing.md', '存在しない')]:
            self.assertRegex(unchecked, f'{name}（[^）]*{reason}')

    def test_word_runs_split_inside_value(self):
        with zipfile.ZipFile(os.path.join(self.root, 'a.docx'), 'w') as z:
            z.writestr('word/document.xml', '<w:p><w:t>first</w:t></w:p><w:p><w:r><w:t>taro@</w:t></w:r><w:r><w:t>corp.test</w:t></w:r></w:p><w:p><w:t>next</w:t></w:p>')
        r = self.run_scan(self.root)
        self.assertIn('a.docx!word/document.xml:2: email: user1' + '@example.com', r.stdout)  # 段落の終わりで行を分ける

    def test_report_uses_relative_paths(self):
        self.write('a.md', EMAIL + '\n')
        r = self.run_scan(self.root, cwd=self.root)
        self.assertIn('a.md:1: email:', r.stdout)
        self.assertNotIn(self.root.replace(os.sep, '/'), r.stdout)

    @unittest.skipIf(hasattr(os, 'geteuid') and os.geteuid() == 0, 'root は読み取り専用のファイルにも書ける')
    def test_unwritable_file_is_unchecked_on_mask(self):
        path = self.write('a.md', EMAIL + '\n')
        os.chmod(path, stat.S_IREAD)
        self.addCleanup(os.chmod, path, stat.S_IREAD | stat.S_IWRITE)
        r = self.run_scan(path, '--mask')
        self.assertRegex(r.stdout.split('未検査:')[1], 'a.md（書き込めない')

    def test_missing_allow_file_fails_with_message(self):
        r = self.run_scan(self.write('a.md', 'x\n'), '--allow-file', os.path.join(self.root, 'none.txt'))
        self.assertEqual(r.returncode, 2)
        self.assertNotIn('Traceback', r.stderr)

    def test_deleted_tracked_file_is_unchecked(self):
        subprocess.run(['git', 'init', '-q'], cwd=self.root, check=True)
        self.write('a.md', 'x\n')
        self.write('b.md', EMAIL + '\n')
        subprocess.run(['git', 'add', 'a.md', 'b.md'], cwd=self.root, check=True)
        os.remove(os.path.join(self.root, 'a.md'))
        r = self.run_scan(cwd=self.root)
        self.assertEqual(r.returncode, 1)
        self.assertIn('b.md:1: email:', r.stdout)
        self.assertIn('a.md（存在しない）', r.stdout.split('未検査:')[1])

    def test_office_breaks_separate_values(self):
        with zipfile.ZipFile(os.path.join(self.root, 'a.docx'), 'w') as z:
            z.writestr('word/document.xml', '<w:p><w:t>tel</w:t><w:tab/><w:t>' + PHONE + '</w:t><w:br/><w:t>a&amp;' + EMAIL + '</w:t></w:p><w:p><w:t>hanako&#64;corp.test</w:t></w:p>')
        r = self.run_scan(self.root)
        self.assertIn(':1: phone:', r.stdout)
        self.assertIn(':1: email: user1' + '@example.com', r.stdout)
        self.assertIn(':2: email: user2' + '@example.com', r.stdout)  # 実体参照の @

    def test_outside_git_without_paths_fails_with_message(self):
        r = self.run_scan(cwd=self.root)
        self.assertEqual(r.returncode, 2)
        self.assertIn('PATH を指定する', r.stderr)
        self.assertNotIn('Traceback', r.stderr)


if __name__ == '__main__':
    unittest.main()
