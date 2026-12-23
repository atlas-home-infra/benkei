#!/usr/bin/env python3
"""skill が使う外部ツールの有無と実行パスを、OS に依らず調べる。

使い方: python3 check_tools.py [tool ...]   引数なしなら全ツール
出力:   <tool>: <実行パス>   または   <tool>: 未導入（setup: README.md#<tool>）
--require を付けると、未導入があれば exit 1。
draw.io は PATH に無くても各 OS の標準インストール先を探す。見つかったパスをそのまま書き出しコマンドに使う。
"""
from __future__ import annotations

import os
import platform
import shutil
import sys
from pathlib import Path

# tool -> (PATH 上の候補名, OS別の標準インストール先)
TOOLS: dict[str, tuple[list[str], dict[str, list[str]]]] = {
    "python": (["python3", "python", "py"], {}),
    "git": (["git"], {}),
    "gh": (["gh"], {}),
    "rg": (["rg"], {}),
    "task": (["task", "go-task"], {}),
    "make": (["make", "gmake"], {}),
    "uv": (["uv"], {}),
    "pnpm": (["pnpm"], {}),
    "ruff": (["ruff"], {}),
    "eslint": (["eslint"], {
        "Windows": ["node_modules/.bin/eslint.cmd"],
        "Darwin": ["node_modules/.bin/eslint"],
        "Linux": ["node_modules/.bin/eslint"],
    }),
    "drawio": (["drawio", "draw.io"], {
        "Windows": [r"%ProgramFiles%\draw.io\draw.io.exe", r"%LOCALAPPDATA%\Programs\draw.io\draw.io.exe"],
        "Darwin": ["/Applications/draw.io.app/Contents/MacOS/draw.io", "~/Applications/draw.io.app/Contents/MacOS/draw.io"],
        "Linux": ["/opt/drawio/drawio", "/snap/bin/drawio"],
    }),
    "java": (["java"], {}),
    "tla": ([], {}),  # tla2tools.jar。PATH ではなく find_tla() で探す
    "elan": (["elan"], {"Windows": ["~/.elan/bin/elan.exe"], "Darwin": ["~/.elan/bin/elan"], "Linux": ["~/.elan/bin/elan"]}),
    "lake": (["lake"], {"Windows": ["~/.elan/bin/lake.exe"], "Darwin": ["~/.elan/bin/lake"], "Linux": ["~/.elan/bin/lake"]}),
    "plantuml": (["plantuml"], {}),
    "dot": (["dot"], {}),
    "mmdc": (["mmdc"], {}),
    "gitleaks": (["gitleaks"], {}),
    "osv-scanner": (["osv-scanner"], {}),
    "semgrep": (["semgrep"], {}),
    "trivy": (["trivy"], {}),
    "node": (["node"], {}),
    "cargo": (["cargo"], {"Windows": ["~/.cargo/bin/cargo.exe"], "Darwin": ["~/.cargo/bin/cargo"], "Linux": ["~/.cargo/bin/cargo"]}),
    "go": (["go"], {}),
    "dotnet": (["dotnet"], {}),
}


ANCHORS = {"ruff": "静的解析", "eslint": "静的解析", "elan": "lean", "lake": "lean", "java": "tla", "plantuml": "plantuml--dot--mmdc", "dot": "plantuml--dot--mmdc", "mmdc": "plantuml--dot--mmdc", "node": "言語の実行環境", "cargo": "言語の実行環境", "go": "言語の実行環境", "dotnet": "言語の実行環境"}
ANCHORS.update(dict.fromkeys(["gitleaks", "osv-scanner", "semgrep", "trivy"], "セキュリティ-scanner"))


def find_tla() -> str | None:
    """環境変数 TLA2TOOLS_JAR、なければ作業ディレクトリの formal/tla/.tools/tla2tools.jar。"""
    for candidate in (os.environ.get("TLA2TOOLS_JAR"), "formal/tla/.tools/tla2tools.jar"):
        if candidate and Path(candidate).is_file():
            return str(Path(candidate).resolve())
    return None


def find(tool: str) -> str | None:
    if tool == "tla":
        return find_tla()
    names, fixed = TOOLS[tool]
    for name in names:
        if path := shutil.which(name):
            return path
    for candidate in fixed.get(platform.system(), []):
        p = Path(os.path.expandvars(os.path.expanduser(candidate)))
        if p.is_file():
            return str(p)
    return None


def main(argv: list[str]) -> int:
    require = "--require" in argv
    tools = [a for a in argv if a != "--require"] or list(TOOLS)
    unknown = [t for t in tools if t not in TOOLS]
    if unknown:
        print(f"未対応のツール: {', '.join(unknown)}（対応: {', '.join(TOOLS)}）", file=sys.stderr)
        return 2
    missing = 0
    for tool in tools:
        path = find(tool)
        missing += path is None
        print(f"{tool}: {path or f'未導入（setup: README.md#{ANCHORS.get(tool, tool)}）'}")
    return 1 if require and missing else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
