#!/usr/bin/env python3
"""scanner の JSON 出力を、secret の値を含まない findings に変換する。

使い方: python3 sanitize_findings.py <gitleaks|semgrep|trivy> <出力ファイル>
出力:   1 行 1 件の JSON。許可した欄だけを書き出す。
secret の値は末尾 4 文字だけ残し、12 文字未満なら残さない。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path


def mask(value: str) -> str:
    return "****" + value[-4:] if len(value) >= 12 else "****"


def gitleaks(data: list[dict]) -> list[dict]:
    return [
        {"rule": f["RuleID"], "file": f["File"], "line": f["StartLine"],
         "commit": (f.get("Commit") or "")[:8], "secret": mask(f.get("Secret", ""))}
        for f in data
    ]


def semgrep(data: dict) -> list[dict]:
    return [
        {"rule": r["check_id"], "file": r["path"], "line": r["start"]["line"],
         "severity": r["extra"].get("severity", ""), "message": r["extra"].get("message", "")}
        for r in data.get("results", [])
    ]


def trivy(data: dict) -> list[dict]:
    return [
        {"rule": m["ID"], "file": r["Target"], "line": m.get("CauseMetadata", {}).get("StartLine"),
         "severity": m.get("Severity", ""), "message": m.get("Title", "")}
        for r in data.get("Results", []) for m in r.get("Misconfigurations") or []
    ]


FORMATS = {"gitleaks": gitleaks, "semgrep": semgrep, "trivy": trivy}


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] not in FORMATS:
        print(f"使い方: sanitize_findings.py <{'|'.join(FORMATS)}> <出力ファイル>", file=sys.stderr)
        return 2
    data = json.loads(Path(argv[1]).read_text(encoding="utf-8") or "null")
    sys.stdout.reconfigure(encoding="utf-8")
    for finding in FORMATS[argv[0]](data or ([] if argv[0] == "gitleaks" else {})):
        print(json.dumps(finding, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
