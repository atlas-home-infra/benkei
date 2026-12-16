#!/usr/bin/env python3
"""Benkei Skill Library の候補検索（決定論的な絞り込みのみ）。

index.json はこの script の位置から相対で解決する（Plugin のキャッシュ先でも動く）。
意味的な適用判断はエージェントが行う。ここでは過度に除外しない:
  - 属性が 'any' の skill、属性を持たない skill はその条件で除外しない
  - --query は除外せず、name / description への一致数で並べ替えるだけ
  - 同じ一致数なら、指定した属性に 'any' ではなく値で一致した数が多い skill を先に出す

例:
  python3 search.py --phase code --capability review
  python3 search.py --query "PR レビュー"
  python3 search.py --list
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parents[3]  # scripts → route-skill → skills → plugin
FILTERS = ("capability", "domain", "technology", "phase")


def matches(skill: dict, field: str, wanted: list[str]) -> bool:
    values = skill["metadata"].get(field)
    if not wanted or not values or "any" in values:
        return True
    return bool(set(values) & set(wanted))


def specific(skill: dict, wanted: dict[str, list[str]]) -> int:
    return sum(bool(set(skill["metadata"].get(f) or []) & set(wanted[f])) for f in FILTERS)


def score(skill: dict, terms: list[str]) -> int:
    text = f"{skill['name']} {skill['description']}".lower()
    return sum(t.lower() in text for t in terms)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for f in FILTERS:
        ap.add_argument(f"--{f}", default="", help="カンマ区切りで複数指定可（いずれかに一致）")
    ap.add_argument("--query", default="", help="空白区切りのキーワード（並べ替えのみ）")
    ap.add_argument("--list", action="store_true", help="全件を出す")
    args = ap.parse_args()

    index = json.loads((PLUGIN_ROOT / "index.json").read_text(encoding="utf-8"))
    wanted = {f: [v.strip() for v in getattr(args, f).split(",") if v.strip()] for f in FILTERS}
    terms = args.query.split()

    hits = [s for s in index["skills"] if args.list or all(matches(s, f, wanted[f]) for f in FILTERS)]
    hits.sort(key=lambda s: (-score(s, terms), -specific(s, wanted), s["name"]))
    out = [
        {
            "name": s["name"],
            "description": s["description"],
            "metadata": s["metadata"],
            "skill_md": str(PLUGIN_ROOT / s["path"]),
            **({"query_score": score(s, terms)} if terms else {}),
        }
        for s in hits
    ]
    json.dump(out, sys.stdout, ensure_ascii=False, indent=2)
    print()
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # Windows の既定コードページでは日本語・絵文字を出せない
    sys.exit(main())
