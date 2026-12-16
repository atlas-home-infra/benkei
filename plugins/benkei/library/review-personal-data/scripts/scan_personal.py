#!/usr/bin/env python3
"""形式で判定できる個人情報を検出し、仮の値に置き換える。

使い方:
  python3 scan_personal.py [PATH ...]            PATH 省略時は git の追跡ファイル全体
  git log -p --all | python3 scan_personal.py --stdin
  --allow PATTERN   除外する値（fnmatch 形式、大文字小文字を区別しない、複数可）。例: '*@corp.example'
  --allow-file F    除外する値を 1 行 1 件で書いたファイル
  --mask            検出した値を仮の値に書き換える。--stdin では書き換えた本文を標準出力に、報告を標準エラーに出す
出力: <場所>:<行>: <種類>: <仮の値>。検出した値そのものは出さない。
      最後に、調べられなかった対象を「未検査」として出す。
終了コード: 検出あり 1、なし 0、実行できない 2。
"""
from __future__ import annotations

import argparse
import fnmatch
import html
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path

DEFAULT_ALLOW = [
    "*@example.com", "*@example.org", "*@example.net", "noreply@*", "*@users.noreply.github.com", "git@*",
]
OFFICE = {".docx", ".xlsx", ".pptx", ".odt", ".ods", ".odp"}
# 画像の解像度指定（名前@2x.拡張子）のようなファイル名をメールアドレスとみなさない
FILE_SUFFIX = {"png", "jpg", "jpeg", "gif", "svg", "webp", "ico", "pdf", "css", "js"}
# 段落・セルの終わりは改行、それ以外のタグは空文字にする。Word は 1 語を複数のタグに分けて保存する
BLOCK_END = re.compile(r"</(?:w:p|a:p|text:p|si|c|row|w:tc|table:table-cell)>")
# タブ・改行のタグは語の区切りなので空白にする
BREAK = re.compile(r"<(?:w:tab|w:br|a:br|text:tab|text:line-break|text:s)\b[^>]*/>")
TAG = re.compile(r"<[^>]+>")


def mynumber_ok(s: str) -> bool:
    digits = [int(c) for c in s]
    body = digits[:11][::-1]  # P1 は検査用数字の 1 つ左
    total = sum(p * (n + 1 if n <= 6 else n - 5) for n, p in enumerate(body, 1))
    r = total % 11
    return digits[11] == (0 if r <= 1 else 11 - r)


def luhn_ok(s: str) -> bool:
    digits = [int(c) for c in re.sub(r"\D", "", s)][::-1]
    total = sum(d if i % 2 == 0 else (d * 2 - 9 if d * 2 > 9 else d * 2) for i, d in enumerate(digits))
    return total % 10 == 0


def phone_ok(s: str) -> bool:
    digits = re.sub(r"\D", "", s)
    return len(digits) in (11, 12) if digits.startswith("81") else len(digits) in (10, 11)


def email_ok(s: str) -> bool:
    return s.rsplit(".", 1)[1].lower() not in FILE_SUFFIX


# 種類 -> (検出の正規表現, 値の検算, 仮の値の書式)
KINDS = {
    # 直前のエスケープ（\n・\uXXXX）は escape_length() で除く
    "email": (re.compile(r"(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"), email_ok, "user{n}@example.com"),
    "phone": (re.compile(r"(?<![\d-])(?:\+81[- ]?\d{1,4}[- ]?\d{1,4}[- ]?\d{4}|0\d{1,4}-\d{1,4}-\d{4}|0[789]0\d{8})(?![\d-])"), phone_ok, "000-0000-{n:04d}"),
    "postal_code": (re.compile(r"〒\s?\d{3}-\d{4}"), None, "〒000-{n:04d}"),
    "my_number": (re.compile(r"(?<!\d)\d{12}(?!\d)"), mynumber_ok, "00000000{n:04d}"),
    "card_number": (re.compile(r"(?<![\d-])(?:\d{13,19}|\d{4}([ -])\d{4}\1\d{4}\1\d{1,7}|\d{4}([ -])\d{6}\2\d{5})(?![\d-])"), luhn_ok, "0000-0000-0000-{n:04d}"),
    # 区切りは /、\、エスケープした \\ のどれか。ユーザー名に < を含むもの（<user>）はプレースホルダーなので対象外
    "home_path": (re.compile(r"(?P<head>/(?:home|Users)/)(?P<uname>[A-Za-z0-9._-]+)/|(?P<whead>[A-Za-z]:(?P<sep>\\\\|\\|/)Users(?P=sep))(?P<wname>[A-Za-z0-9._-]+)(?P=sep)"), None, None),
}
# 仮の値を再検出しない
PLACEHOLDER_ALLOW = [re.sub(r"\{n[^}]*\}", "*", fmt) for _, _, fmt in KINDS.values() if fmt]


def escape_length(line: str, start: int) -> int:
    """start の直前の \\ が奇数個なら、start から始まるエスケープの長さを返す。偶数個なら \\ 自体のエスケープなので 0。"""
    backslashes = len(line[:start]) - len(line[:start].rstrip("\\"))
    if backslashes % 2 == 0:
        return 0
    if re.match(r"u[0-9A-Fa-f]{4}", line[start:]):
        return 5
    return 1 if line[start:start + 1] in ("n", "r", "t", "b", "f") else 0


class Scanner:
    def __init__(self, allow: list[str]):
        self.allow = [a.lower() for a in allow]
        self.numbers: dict[tuple[str, str], int] = {}
        self.counts: dict[str, int] = {}

    def placeholder(self, kind: str, value: str, m: re.Match) -> str:
        # home_path は表記（/・\・\\）が違っても、同じユーザー名なら同じ番号にする
        key = (kind, m.group("uname") or m.group("wname")) if kind == "home_path" else (kind, value)
        if key not in self.numbers:
            self.numbers[key] = self.counts[kind] = self.counts.get(kind, 0) + 1
        n = self.numbers[key]
        if kind != "home_path":
            return KINDS[kind][2].format(n=n)
        head, sep = (m.group("whead"), m.group("sep")) if m.group("whead") else (m.group("head"), "/")
        return f"{head}<user{n}>{sep}"

    def find(self, line: str) -> list[tuple[int, int, str, str, re.Match]]:
        """(開始, 終了, 種類, 値, 一致) の一覧を、開始の順に返す。"""
        hits: list[tuple[int, int, str, str, re.Match]] = []
        for kind, (pattern, valid, _) in KINDS.items():
            for m in pattern.finditer(line):
                start = m.start() + (escape_length(line, m.start()) if kind == "email" else 0)
                value = line[start:m.end()]
                if value.startswith("@") or (valid and not valid(value)):
                    continue
                if any(fnmatch.fnmatchcase(value.lower(), a) for a in self.allow):
                    continue
                if any(h[0] < m.end() and start < h[1] for h in hits):
                    continue  # 先に検出した種類と重なる範囲は数えない
                hits.append((start, m.end(), kind, value, m))
        return sorted(hits, key=lambda h: h[0])

    def scan_text(self, text: str, where: str) -> tuple[list[str], str]:
        report, out = [], []
        for n, line in enumerate(text.split("\n"), 1):
            hits = self.find(line)
            report += [f"{where}:{n}: {kind}: {self.placeholder(kind, value, m)}" for _, _, kind, value, m in hits]
            for start, end, kind, value, m in reversed(hits):
                line = line[:start] + self.placeholder(kind, value, m) + line[end:]
            out.append(line)
        return report, "\n".join(out)


def tracked_files() -> list[Path]:
    try:
        root = Path(subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=True).stdout.strip())
        out = subprocess.run(["git", "-C", str(root), "ls-files", "-z"], capture_output=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        print("git の追跡ファイルを取得できない。git の作業ツリーで実行するか、PATH を指定する", file=sys.stderr)
        sys.exit(2)
    return [root / os.fsdecode(p) for p in out.split(b"\0") if p]


def expand(paths: list[str]) -> list[Path]:
    files: list[Path] = []
    for p in map(Path, paths):
        files.extend(sorted(x for x in p.rglob("*") if x.is_file() and ".git" not in x.parts) if p.is_dir() else [p])
    return files


def display(f: Path) -> str:
    """報告に絶対パス（ホームのパス）を出さないよう、作業ディレクトリからの相対パスにする。"""
    try:
        return Path(os.path.relpath(f)).as_posix()
    except ValueError:  # Windows でドライブが違う
        return f.as_posix()


def read_text(f: Path) -> tuple[str | None, str]:
    """(本文, 読めない理由) を返す。"""
    try:
        data = f.read_bytes()
    except OSError as e:
        return None, f"読めない: {e.strerror or e}"
    if b"\0" in data[:8192]:
        return None, "バイナリ・画像・UTF-16"
    try:
        return data.decode("utf-8"), ""
    except UnicodeDecodeError:
        return None, "UTF-8 以外の文字コード"


def scan_office(f: Path, scanner: Scanner, rel: str) -> tuple[list[str], str]:
    report: list[str] = []
    try:
        with zipfile.ZipFile(f) as z:
            for name in z.namelist():
                if name.endswith(".xml"):
                    xml = z.read(name).decode("utf-8", "replace")
                    text = html.unescape(TAG.sub("", BREAK.sub(" ", BLOCK_END.sub("\n", xml))))
                    report += scanner.scan_text(text, f"{rel}!{name}")[0]
    except (OSError, zipfile.BadZipFile, RuntimeError) as e:  # RuntimeError: 暗号化された zip
        return report, f"読めない形式: {e}"
    return report, ""


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--stdin", action="store_true")
    ap.add_argument("--allow", action="append", default=[])
    ap.add_argument("--allow-file")
    ap.add_argument("--mask", action="store_true")
    args = ap.parse_args(argv)

    allow = DEFAULT_ALLOW + PLACEHOLDER_ALLOW + args.allow
    if args.allow_file:
        try:
            allow += [x.strip() for x in Path(args.allow_file).read_text(encoding="utf-8").splitlines() if x.strip()]
        except (OSError, UnicodeDecodeError) as e:
            print(f"除外ファイルを読めない: {e}", file=sys.stderr)
            return 2
    scanner = Scanner(allow)

    if args.stdin:
        data = sys.stdin.buffer.read()
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            if args.mask:
                print("UTF-8 以外のバイトを含むので書き換えない", file=sys.stderr)
                return 2
            print("未検査: <stdin> の UTF-8 以外のバイト（その部分を除いて調べた）", file=sys.stderr)
            text = data.decode("utf-8", "replace")
        report, masked = scanner.scan_text(text, "<stdin>")
        if args.mask:
            sys.stdout.buffer.write(masked.encode("utf-8"))  # 改行コードを保つ
        if report:
            print("\n".join(report), file=sys.stderr if args.mask else sys.stdout)
        return 1 if report else 0

    report: list[str] = []
    unchecked: list[str] = []
    for f in (expand(args.paths) if args.paths else tracked_files()):
        rel = display(f)
        if not f.exists():
            unchecked.append(f"{rel}（存在しない）")
            continue
        if f.suffix.lower() in OFFICE:
            found, reason = scan_office(f, scanner, rel)
            report += found
            if reason:
                unchecked.append(f"{rel}（{reason}）")
            elif args.mask and found:
                unchecked.append(f"{rel}（Office 形式は書き換えない。元のアプリで書き換える）")
            continue
        text, reason = read_text(f)
        if text is None:
            unchecked.append(f"{rel}（{reason}）")
            continue
        found, masked = scanner.scan_text(text, rel)
        report += found
        if args.mask and found:
            try:
                f.write_bytes(masked.encode("utf-8"))
            except OSError as e:
                unchecked.append(f"{rel}（書き込めない: {e.strerror or e}）")

    if report:
        print("\n".join(report))
    if unchecked:
        print("未検査:")
        print("\n".join(f"  {u}" for u in unchecked))
    return 1 if report else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
