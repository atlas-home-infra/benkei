#!/usr/bin/env python3
"""形式で判定できる個人情報を検出し、仮の値で mask する。

使い方:
  python3 scan_personal.py [PATH ...]            PATH 省略時は git の追跡ファイル
  python3 scan_personal.py --stdin < body.md     Issue・PR の本文や `git log -p` の出力
  --allow PATTERN   除外する値（fnmatch 形式、複数可）。例: '*@corp.example'
  --allow-file F    除外する値を 1 行 1 件で書いたファイル
  --mask            検出した値を仮の値に書き換える。--stdin では書き換えた本文を標準出力に出す
出力: <場所>:<行>: <種類>: <仮の値>。検出した値そのものは出さない。
      最後に、調べられなかったファイルを「未検査」として出す。
終了コード: 検出あり 1、なし 0。
"""
from __future__ import annotations

import argparse
import fnmatch
import re
import subprocess
import sys
import zipfile
from pathlib import Path

DEFAULT_ALLOW = [
    "*@example.com", "*@example.org", "*@example.net", "noreply@*", "*@users.noreply.github.com", "git@github.com",
    *(f"/{d}/user*/" for d in ("home", "Users")), "C:\\Users\\user*\\",
]
OFFICE = {".docx", ".xlsx", ".pptx", ".odt", ".ods", ".odp"}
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


# 種類 -> (検出の正規表現, 値の検算, 仮の値の書式)
KINDS = {
    "email": (re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"), None, "user{n}@example.com"),
    "phone": (re.compile(r"(?<![\d-])(?:\+81[- ]?\d{1,4}[- ]?\d{1,4}[- ]?\d{4}|0\d{1,4}-\d{1,4}-\d{4}|0[789]0\d{8})(?![\d-])"), None, "000-0000-{n:04d}"),
    "postal_code": (re.compile(r"〒\s?\d{3}-\d{4}"), None, "〒000-{n:04d}"),
    "my_number": (re.compile(r"(?<!\d)\d{12}(?!\d)"), mynumber_ok, "00000000{n:04d}"),
    "card_number": (re.compile(r"(?<![\d-])(?:\d{13,19}|\d{4}([ -])\d{4}\1\d{4}\1\d{1,7}|\d{4}([ -])\d{6}\2\d{5})(?![\d-])"), luhn_ok, "0000-0000-0000-{n:04d}"),
    "home_path": (re.compile(r"/(?:home|Users)/[A-Za-z0-9._-]+/|[A-Za-z]:\\Users\\[A-Za-z0-9._-]+\\"), None, None),
}
# mask した値を再検出しない
PLACEHOLDER_ALLOW = [re.sub(r"\{n[^}]*\}", "*", fmt) for _, _, fmt in KINDS.values() if fmt]


class Scanner:
    def __init__(self, allow: list[str]):
        self.allow = allow
        self.placeholders: dict[tuple[str, str], str] = {}
        self.counts: dict[str, int] = {}

    def placeholder(self, kind: str, value: str) -> str:
        key = (kind, value)
        if key not in self.placeholders:
            n = self.counts[kind] = self.counts.get(kind, 0) + 1
            fmt = KINDS[kind][2]
            if fmt is None:  # home_path: 区切り文字と接頭辞を保つ
                prefix = value[: value.index("Users\\") + 6] if "\\" in value else value[: value.index("/", 1) + 1]
                sep = "\\" if "\\" in value else "/"
                self.placeholders[key] = f"{prefix}user{n}{sep}"
            else:
                self.placeholders[key] = fmt.format(n=n)
        return self.placeholders[key]

    def find(self, line: str) -> list[tuple[int, int, str, str]]:
        hits: list[tuple[int, int, str, str]] = []
        for kind, (pattern, valid, _) in KINDS.items():
            for m in pattern.finditer(line):
                value = m.group()
                if valid and not valid(value):
                    continue
                if any(fnmatch.fnmatchcase(value, a) for a in self.allow):
                    continue
                if any(s < m.end() and m.start() < e for s, e, _, _ in hits):
                    continue  # 先に検出した種類と重なる範囲は数えない
                hits.append((m.start(), m.end(), kind, value))
        return sorted(hits)

    def scan_text(self, text: str, where: str) -> tuple[list[str], str]:
        report, out = [], []
        for n, line in enumerate(text.split("\n"), 1):
            hits = self.find(line)
            for _, _, kind, value in hits:
                report.append(f"{where}:{n}: {kind}: {self.placeholder(kind, value)}")
            for s, e, kind, value in reversed(hits):
                line = line[:s] + self.placeholder(kind, value) + line[e:]
            out.append(line)
        return report, "\n".join(out)


def tracked_files() -> list[Path]:
    out = subprocess.run(["git", "ls-files", "-z"], capture_output=True, check=True).stdout
    return [Path(p) for p in out.decode("utf-8").split("\0") if p]


def expand(paths: list[str]) -> list[Path]:
    files: list[Path] = []
    for p in map(Path, paths):
        files.extend(sorted(x for x in p.rglob("*") if x.is_file() and ".git" not in x.parts) if p.is_dir() else [p])
    return files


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
        allow += [x.strip() for x in Path(args.allow_file).read_text(encoding="utf-8").splitlines() if x.strip()]
    scanner = Scanner(allow)

    if args.stdin:
        report, masked = scanner.scan_text(sys.stdin.buffer.read().decode("utf-8"), "<stdin>")  # 改行コードを保つ
        if args.mask:
            sys.stdout.buffer.write(masked.encode("utf-8"))
        else:
            print("\n".join(report))
        return 1 if report else 0

    report: list[str] = []
    unchecked: list[str] = []
    for f in (expand(args.paths) if args.paths else tracked_files()):
        rel = f.as_posix()
        if f.suffix.lower() in OFFICE:
            try:
                with zipfile.ZipFile(f) as z:
                    for name in z.namelist():
                        if name.endswith(".xml"):
                            text = TAG.sub(" ", z.read(name).decode("utf-8", "replace"))
                            report += scanner.scan_text(text, f"{rel}!{name}")[0]
            except zipfile.BadZipFile:
                unchecked.append(f"{rel}（読めない形式）")
                continue
            if args.mask:
                unchecked.append(f"{rel}（mask 未対応。元のアプリで書き換える）")
            continue
        data = f.read_bytes()
        try:
            if b"\0" in data[:8192]:
                raise UnicodeDecodeError("utf-8", b"", 0, 1, "binary")
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            unchecked.append(f"{rel}（バイナリ・画像）")
            continue
        found, masked = scanner.scan_text(text, rel)
        report += found
        if args.mask and found:
            f.write_bytes(masked.encode("utf-8"))

    print("\n".join(report))
    if unchecked:
        print("未検査:")
        print("\n".join(f"  {u}" for u in unchecked))
    return 1 if report else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
