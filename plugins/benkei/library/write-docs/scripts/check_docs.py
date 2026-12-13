#!/usr/bin/env python3
"""ドキュメントの完了前チェック（write-docs skill §7）。

使い方: python3 check_docs.py [docs_dir ...] [--exclude PATH ...] [--skip CHECK ...]
チェック内容（括弧内は --skip で外すときの名前）:
  1. Markdownの相対リンク・画像リンクのリンク切れ（links）
  2. Issue / PR番号（#12、issues/12）の混入（issues）
  3. 図の編集元（.drawio / .puml / .mmd）に対応する .svg の有無（svg）
  4. .md を含む各フォルダの README.md の有無（readme）
問題があれば一覧を表示して終了コード1で終わる。
"""
import argparse
import os
import re
import sys

LINK = re.compile(r'\]\(([^)\s]+)\)')
ISSUE = re.compile(r'(?<![\w&])#\d{1,4}\b|issues/\d+|pull/\d+')
FENCE = re.compile(r'```.*?```', re.S)
INLINE = re.compile(r'`[^`\n]*`')
SKIP_DIRS = {'node_modules', '.git', '.venv', '.next', 'dist', 'build'}
CHECKS = {'links': 'リンク切れ', 'issues': 'Issue番号', 'svg': '書き出し漏れ', 'readme': 'README'}


def md_files(roots, excludes):
    for root in roots:
        for d, dirs, files in os.walk(root):
            dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
            if any(os.path.normpath(d).startswith(os.path.normpath(e)) for e in excludes):
                continue
            for f in files:
                yield os.path.join(d, f)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('roots', nargs='*', default=['docs'])
    ap.add_argument('--exclude', nargs='*', default=[], help='対象外のパス（例: docs/features）')
    ap.add_argument('--skip', nargs='+', action='extend', default=[], choices=CHECKS, help='実行しない検査')
    a = ap.parse_args()
    enabled = [c for c in CHECKS if c not in a.skip]

    problems = []
    all_files = list(md_files(a.roots, a.exclude))
    folders_with_md = set()

    for path in all_files:
        base, ext = os.path.splitext(path)
        d = os.path.dirname(path)
        if ext == '.md':
            folders_with_md.add(d)
            text = open(path, encoding='utf-8').read()
            # コードブロックは改行だけ残し、行番号を元のファイルと揃える
            body = INLINE.sub('', FENCE.sub(lambda m: '\n' * m.group().count('\n'), text))
            for i, (orig, line) in enumerate(zip(text.split('\n'), body.split('\n')), 1):
                if 'links' in enabled:
                    for m in LINK.finditer(line):
                        t = m.group(1).split('#')[0]
                        if not t or t.startswith(('http://', 'https://', 'mailto:')):
                            continue
                        if not os.path.exists(os.path.normpath(os.path.join(d, t))):
                            problems.append(f'リンク切れ: {path}:{i} -> {m.group(1)}')
                if 'issues' in enabled and ISSUE.search(line):
                    problems.append(f'Issue/PR番号: {path}:{i}: {orig.strip()[:60]}')
        elif ext in ('.drawio', '.puml', '.mmd'):
            if 'svg' in enabled and not os.path.exists(base + '.svg'):
                problems.append(f'書き出し漏れ（.svgなし）: {path}')

    for d in sorted(folders_with_md if 'readme' in enabled else []):
        if not os.path.exists(os.path.join(d, 'README.md')):
            problems.append(f'README.mdなし: {d}/')

    if problems:
        print('\n'.join(problems))
        print(f'\n{len(problems)} 件の問題')
        sys.exit(1)
    print(f"問題なし（{'・'.join(CHECKS[c] for c in enabled)}）")


if __name__ == '__main__':
    main()
