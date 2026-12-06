#!/usr/bin/env python3
"""PR本文に書く事実を集める（write-pr skill）。OS に依らず動く（git・gh を使う）。

使い方: python3 pr_facts.py [base]   base 既定: origin/main
"""
from __future__ import annotations

import re
import subprocess
import sys
from collections import defaultdict


def run(*args: str, check: bool = True) -> str:
    r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8")
    if check and r.returncode != 0:
        sys.exit(f"失敗: {' '.join(args)}\n{r.stderr.strip()}")
    return r.stdout.strip() if r.returncode == 0 else ""


def main() -> None:
    base = sys.argv[1] if len(sys.argv) > 1 else "origin/main"
    run("git", "fetch", "-q", "origin", check=False)

    print("== ブランチ / HEAD / base ==")
    print(f"branch: {run('git', 'branch', '--show-current')}")
    print(f"head:   {run('git', 'rev-parse', '--short', 'HEAD')}  ({run('git', 'rev-parse', 'HEAD')})")
    print(f"base:   {base}  ({run('git', 'rev-parse', '--short', base)})")
    remote = run("git", "remote", "get-url", "origin", check=False)
    repo = re.sub(r"^(git@github\.com:|https://github\.com/)|\.git$", "", remote)
    print(f"repo:   {repo}")

    print("\n== コミット（古い順） ==")
    log = run("git", "log", "--reverse", "--format=%h %s", f"{base}..HEAD")
    print(log)
    print(f"合計: {run('git', 'rev-list', '--count', f'{base}..HEAD')} コミット")

    print("\n== 変更ファイル数・行数 ==")
    print(run("git", "diff", "--shortstat", f"{base}...HEAD"))

    print("\n== ディレクトリ別（追加/削除/ファイル数） ==")
    stats: dict[str, list[int]] = defaultdict(lambda: [0, 0, 0])
    for line in run("git", "diff", "--numstat", f"{base}...HEAD").splitlines():
        added, removed, path = line.split("\t", 2)
        parts = path.split("/")
        key = "/".join(parts[:2]) if len(parts) > 2 else parts[0]
        s = stats[key]
        s[0] += int(added) if added.isdigit() else 0  # バイナリは "-"
        s[1] += int(removed) if removed.isdigit() else 0
        s[2] += 1
    for key in sorted(stats):
        a, r, n = stats[key]
        print(f"{key:<40} +{a} -{r} ({n} files)")

    print("\n== 未コミットの変更 ==")
    print("\n".join(run("git", "status", "--short").splitlines()[:20]))

    print("\n== PR / CI ==")
    pr = run("gh", "pr", "view", "--json", "number,url,headRefOid",
             "-q", '"PR #\\(.number) \\(.url)\\nPRのhead: \\(.headRefOid[0:7])"', check=False)
    if pr:
        print(pr)
        print(run("gh", "pr", "checks", check=False))
    else:
        print("（このブランチのPRはまだない、または gh 未導入・未認証）")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
