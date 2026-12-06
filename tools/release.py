#!/usr/bin/env python3
"""Benkei のリリース補助。deploy-claude / deploy-codex workflow から呼ぶ。

  python3 tools/release.py version
      両ランタイムの plugin.json と marketplace のバージョン・名前が揃っているか検証し、バージョンを出力する。

  python3 tools/release.py bump-check <base-ref>
      <base-ref> から Plugin の中身が変わったのにバージョンが上がっていなければ exit 1（PR 用）。
      Claude Code・Codex とも Plugin をバージョン単位でキャッシュするため、上げ忘れると利用者に更新が届かない。

  python3 tools/release.py dist {claude|codex} <out-dir>
      ランタイム別の配布物（Marketplace + Plugin。他ランタイムのファイルは含めない）を <out-dir> に組み立てる。

外部依存なし（標準ライブラリのみ）。
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CONFIG = json.loads((REPO / "benkei.config.json").read_text(encoding="utf-8"))
PLUGIN = REPO / CONFIG["plugin_root"]

RUNTIMES = {
    "claude": {
        "manifest": ".claude-plugin/plugin.json",
        "marketplace": ".claude-plugin/marketplace.json",
        "drop": [".codex-plugin"],
    },
    "codex": {
        "manifest": ".codex-plugin/plugin.json",
        "marketplace": ".agents/plugins/marketplace.json",
        "drop": [".claude-plugin"],
    },
}
ROOT_FILES = ["README.md", "LICENSE"]  # あれば配布物に含める
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def version() -> str:
    errors, versions = [], {}
    for rt, spec in RUNTIMES.items():
        manifest = load(PLUGIN / spec["manifest"])
        versions[rt] = manifest.get("version", "")
        if manifest.get("name") != PLUGIN.name:
            errors.append(f"{rt}: plugin.json の name が {PLUGIN.name!r} でない")
        market = load(REPO / spec["marketplace"])
        names = [p["name"] for p in market.get("plugins", [])]
        if names != [PLUGIN.name]:
            errors.append(f"{rt}: marketplace の plugins が [{PLUGIN.name!r}] でない: {names}")
        entry_version = market["plugins"][0].get("version") if names else None
        if entry_version and entry_version != versions[rt]:
            errors.append(f"{rt}: marketplace の version {entry_version} と plugin.json が食い違う")
    if len(set(versions.values())) != 1:
        errors.append(f"ランタイム間でバージョンが食い違う: {versions}")
    v = next(iter(versions.values()))
    if not SEMVER.fullmatch(v):
        errors.append(f"バージョン {v!r} が x.y.z 形式でない")
    if errors:
        sys.exit("\n".join(f"error: {e}" for e in errors))
    return v


def git(*args: str) -> str:
    return subprocess.run(["git", "-C", str(REPO), *args], check=True, capture_output=True, text=True).stdout


def bump_check(base: str) -> None:
    current = version()
    rel = PLUGIN.relative_to(REPO).as_posix()
    if not git("diff", "--name-only", f"{base}...HEAD", "--", rel).strip():
        print(f"ok: Plugin に変更なし（{current}）")
        return
    try:
        old = json.loads(git("show", f"{base}:{rel}/.claude-plugin/plugin.json"))["version"]
    except subprocess.CalledProcessError:
        print(f"ok: {base} に Plugin がない（初回）")
        return
    as_tuple = lambda s: tuple(int(x) for x in s.split("."))
    if as_tuple(current) <= as_tuple(old):
        sys.exit(f"error: Plugin が変わったのにバージョンが上がっていない（{old} → {current}）。"
                 "両方の plugin.json の version を上げる")
    print(f"ok: {old} → {current}")


def dist(runtime: str, out: Path) -> None:
    spec = RUNTIMES[runtime]
    v = version()
    if out.exists():
        shutil.rmtree(out)
    rel = PLUGIN.relative_to(REPO)
    shutil.copytree(PLUGIN, out / rel, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", *spec["drop"]))
    (out / spec["marketplace"]).parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(REPO / spec["marketplace"], out / spec["marketplace"])
    sys.path.insert(0, str(REPO / "tools"))
    from build import check_links
    if errors := check_links(out / rel):
        sys.exit("\n".join(f"error: 配布物 {e}" for e in errors))
    for name in ROOT_FILES:
        if (REPO / name).exists():
            shutil.copy2(REPO / name, out / name)
    print(f"ok: {runtime} {v} → {out}")


def main(argv: list[str]) -> None:
    match argv:
        case ["version"]:
            print(version())
        case ["bump-check", base]:
            bump_check(base)
        case ["dist", runtime, out] if runtime in RUNTIMES:
            dist(runtime, Path(out).resolve())
        case _:
            sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
