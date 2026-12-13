#!/usr/bin/env python3
"""UserPromptSubmit hook: 毎ターン、skill を選ぶ前に route-skill で候補を確かめるよう促す。"""
import json
import sys

MESSAGE = (
    "このターンの作業に使う skill は、選ぶ前に benkei:route-skill で候補を確かめる。"
    "同じ作業の skill がプロジェクトにあれば、そちらを優先する。"
)

sys.stdout.reconfigure(encoding="utf-8")
print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": MESSAGE}}, ensure_ascii=False))
