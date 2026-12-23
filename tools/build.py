#!/usr/bin/env python3
"""Benkei の生成処理。

正本（library/ 配下の SKILL.md frontmatter）から次を生成する:
  - <plugin_root>/index.json            route-skill の検索用 Manifest
  - <plugin_root>/skills/<name>/        benkei.config.json の expose に挙げた skill のコピー

使い方:
  python3 tools/build.py           生成する
  python3 tools/build.py --check   検証のみ。語彙違反・生成物のずれがあれば exit 1（CI用）

外部依存なし（標準ライブラリのみ）。
"""
from __future__ import annotations

import argparse
import filecmp
import json
import re
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
ROUTER = "route-skill"  # skills/ 直下に常駐する手書き skill。生成対象外。


def parse_frontmatter(text: str) -> dict:
    """SKILL.md の frontmatter を読む。

    PyYAML に依存しないため、必要な部分集合（`key: value` と 1 段の入れ子）だけを扱う。
    それ以外の書式が来たら黙って誤読せずエラーにする。
    """
    if not text.startswith("---\n"):
        raise ValueError("frontmatter がない")
    try:
        body = text[4:text.index("\n---\n", 4)]
    except ValueError:
        raise ValueError("frontmatter が閉じていない") from None
    data: dict = {}
    current: dict | None = None
    for lineno, line in enumerate(body.splitlines(), 2):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        m = re.fullmatch(r"( *)([A-Za-z0-9_.-]+):(?: (.*))?", line)
        if not m:
            raise ValueError(f"{lineno}行目を解釈できない: {line!r}")
        indent, key, value = len(m.group(1)), m.group(2), (m.group(3) or "").strip()
        if indent == 0:
            if value:
                data[key] = value.strip("\"'")
                current = None
            else:
                current = data[key] = {}
        elif indent == 2 and current is not None and value:
            current[key] = value.strip("\"'")
        else:
            raise ValueError(f"{lineno}行目の入れ子は未対応: {line!r}")
    return data


def split_values(value: str) -> list[str]:
    return [v.strip() for v in value.split(",") if v.strip()]


def validate(name: str, fm: dict, vocab: dict) -> list[str]:
    errors = []
    if fm.get("name") != name:
        errors.append(f"{name}: name がディレクトリ名と一致しない ({fm.get('name')!r})")
    if not fm.get("description"):
        errors.append(f"{name}: description がない")
    meta = fm.get("metadata")
    if not isinstance(meta, dict):
        return errors + [f"{name}: metadata がない"]
    for field in vocab["required"]:
        if field not in meta:
            errors.append(f"{name}: metadata.{field} は必須")
    pattern = re.compile(vocab["free_form_pattern"])
    for field, value in meta.items():
        if field not in vocab["fields"]:
            errors.append(f"{name}: 未定義の metadata.{field}")
            continue
        allowed = vocab["fields"][field]
        for v in split_values(value):
            if allowed is None:
                if not pattern.fullmatch(v):
                    errors.append(f"{name}: metadata.{field} の値 {v!r} が書式に合わない")
            elif v not in allowed:
                errors.append(f"{name}: metadata.{field} の値 {v!r} は語彙にない")
    return errors


def build_index(plugin: Path, vocab: dict) -> tuple[dict, list[str]]:
    skills, errors = [], []
    for skill_md in sorted((plugin / "library").glob("*/SKILL.md")):
        name = skill_md.parent.name
        try:
            fm = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
        except ValueError as e:
            errors.append(f"{name}: {e}")
            continue
        errors += validate(name, fm, vocab)
        meta = fm.get("metadata") if isinstance(fm.get("metadata"), dict) else {}
        skills.append({
            "name": name,
            "description": fm.get("description", ""),
            "path": f"library/{name}/SKILL.md",
            "metadata": {k: split_values(v) for k, v in meta.items()},
        })
    return {"generated_by": "tools/build.py", "skills": skills}, errors


LINK = re.compile(r"\]\(([^)\s]+)\)")
FENCE = re.compile(r"```.*?```", re.S)


def check_links(plugin: Path) -> list[str]:
    """Plugin 内の Markdown の相対リンクが、Plugin 内の実在するファイルを指すか検査する。

    Plugin はキャッシュへコピーされて動くため、Plugin 外を指すリンクは配布先で必ず切れる。
    library/ と、生成した skills/ のコピーの両方で解決することもここで保証する。
    """
    errors, root = [], plugin.resolve()
    for md in sorted(plugin.rglob("*.md")):
        text = FENCE.sub("", md.read_text(encoding="utf-8"))
        for target in LINK.findall(text):
            if re.match(r"^[a-z][a-z0-9+.-]*:|^#", target):
                continue
            dest = (md.parent / target.split("#", 1)[0]).resolve()
            where = md.relative_to(plugin).as_posix()
            if not dest.is_relative_to(root):
                errors.append(f"{where}: Plugin 外へのリンク {target}")
            elif not dest.exists():
                errors.append(f"{where}: リンク切れ {target}")
    return errors


EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF]")


def check_emoji(plugin: Path) -> list[str]:
    """Unicode 絵文字を禁止する。OS によって表示されないため、GitHub 向けは `:red_circle:` 等のショートコードで書く。"""
    errors = []
    for f in sorted(p for p in plugin.rglob("*") if p.suffix in {".md", ".py", ".json", ".yaml", ".yml"}):
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if m := EMOJI.search(line):
                errors.append(f"{f.relative_to(plugin).as_posix()}:{n}: Unicode 絵文字 {m.group()!r}。ショートコードで書く")
    return errors


# 個人を特定する値。skill は配布され、誰の環境でも動く必要がある
PERSONAL = [
    (re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}"), "メールアドレス"),
    # Windows は区切りが \、エスケープした \\、/ のどれでも検出する
    (re.compile(r"/home/[a-z_][a-z0-9_-]*/|/Users/[^/\s<]+/|[A-Za-z]:(\\\\|\\|/)Users\1[^\\/\s<%]+\1"), "ユーザーのホームの絶対パス"),
]
PERSONAL_ALLOW = re.compile(r"noreply@|@example\.(com|org)|git@github\.com")


def check_personal(plugin: Path) -> list[str]:
    """メールアドレス・ホームディレクトリの絶対パスなど、個人の値の混入を禁止する。"""
    errors = []
    for f in sorted(p for p in plugin.rglob("*") if p.is_file() and p.suffix in {".md", ".py", ".json", ".yaml", ".yml", ".sh", ".toml"}):
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            for pattern, label in PERSONAL:
                for m in pattern.finditer(line):
                    if not PERSONAL_ALLOW.search(m.group()):
                        errors.append(f"{f.relative_to(plugin).as_posix()}:{n}: {label} {m.group()!r}。`/home/<user>/` のように <> のプレースホルダーにする")
    return errors


def check_structure(plugin: Path) -> list[str]:
    """手順を `## Phase N` > `### STEP N.M` で書き、各 Phase に完了条件を置く。

    共通手順（shared/*-core.md）を参照する skill は、追加分を共通手順の STEP に対応させて書くので対象外。
    """
    errors = []
    shared = plugin / "shared"
    files = sorted((plugin / "library").glob("*/SKILL.md")) + [plugin / "skills" / ROUTER / "SKILL.md"] + sorted(shared.glob("*-core.md")) + [shared / "test-design.md"]
    for f in files:
        text = FENCE.sub("", f.read_text(encoding="utf-8"))
        rel = f.relative_to(plugin).as_posix()
        if f.name == "SKILL.md" and CORE_LINK.search(text):
            continue
        phases = re.split(r"^## (?=Phase \d+)", text, flags=re.M)[1:]
        if not phases:
            errors.append(f"{rel}: `## Phase N` がない")
        for ph in phases:
            body = re.split(r"^## ", ph, flags=re.M)[0]
            title = ph.splitlines()[0]
            if "完了条件" not in body:
                errors.append(f"{rel}: {title} に完了条件がない")
            if not re.search(r"^### STEP \d+\.\d+", body, flags=re.M):
                errors.append(f"{rel}: {title} に `### STEP N.M` がない")
    return errors


CORE_LINK = re.compile(r"\(\.\./\.\./shared/[a-z-]+-core\.md\)")


def check_banned(plugin: Path) -> list[str]:
    """多義語（schemas/banned-terms.json）が library/・shared/ の Markdown に残っていないか検査する。"""
    terms = json.loads((REPO / "schemas/banned-terms.json").read_text(encoding="utf-8"))["terms"]
    errors = []
    for md in sorted([*(plugin / "library").rglob("*.md"), *(plugin / "shared").rglob("*.md"), *(plugin / "agents").rglob("*.md")]):
        if md.name in ("glossary.md", "writing-rules.md"):
            continue
        text = md.read_text(encoding="utf-8")
        for term, hint in terms.items():
            if term in text:
                errors.append(f"{md.relative_to(plugin).as_posix()}: 多義語「{term}」を使わない（{hint}）")
    return errors


USES = re.compile(r"^\s*(?:-\s*)?uses:\s*([^\s#]+)")


def check_actions(workflows: Path) -> list[str]:
    """GitHub Actions の action は commit SHA、docker:// のイメージは digest で指定する。tag は書き換えられるため。"""
    errors = []
    for f in sorted(workflows.glob("*.y*ml")):
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            m = USES.match(line)
            if m and not m.group(1).startswith("./") and not re.search(r"@([0-9a-f]{40}|sha256:[0-9a-f]{64})$", m.group(1)):
                errors.append(f".github/workflows/{f.name}:{n}: {m.group(1)} を commit SHA で固定する（例: owner/repo@<40 桁の SHA> # vX.Y.Z）")
    return errors


def dirs_equal(a: Path, b: Path) -> bool:
    cmp = filecmp.dircmp(a, b)
    if cmp.left_only or cmp.right_only or cmp.funny_files:
        return False
    _, mismatch, errs = filecmp.cmpfiles(a, b, cmp.common_files, shallow=False)
    if mismatch or errs:
        return False
    return all(dirs_equal(a / d, b / d) for d in cmp.common_dirs)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="生成せずに検証する")
    ap.add_argument("--links", metavar="PLUGIN_DIR", help="指定した Plugin（配布物・インストール先）のリンクだけ検査する")
    args = ap.parse_args()

    if args.links:
        errors = check_links(Path(args.links))
        for e in errors:
            print(f"error: {e}", file=sys.stderr)
        if errors:
            return 1
        print("ok: links")
        return 0

    config = json.loads((REPO / "benkei.config.json").read_text(encoding="utf-8"))
    vocab = json.loads((REPO / "schemas/vocabulary.json").read_text(encoding="utf-8"))
    plugin = REPO / config["plugin_root"]
    library, skills_dir = plugin / "library", plugin / "skills"

    index, errors = build_index(plugin, vocab)
    known = {s["name"] for s in index["skills"]}
    for name in config["expose"]:
        if name not in known:
            errors.append(f"expose に挙げた {name!r} が library/ にない")
        if name == ROUTER:
            errors.append(f"{ROUTER} は手書きで skills/ に置く。expose に入れない")

    index_text = json.dumps(index, ensure_ascii=False, indent=2) + "\n"
    index_path = plugin / "index.json"
    expected = set(config["expose"]) | {ROUTER}
    present = {p.name for p in skills_dir.iterdir() if p.is_dir()} if skills_dir.exists() else set()

    if args.check:
        if not index_path.exists() or index_path.read_text(encoding="utf-8") != index_text:
            errors.append("index.json が正本とずれている。tools/build.py を実行してコミットする")
        for name in sorted(present - expected):
            errors.append(f"skills/{name} は expose にない（生成物の取り残し）")
        for name in sorted(set(config["expose"]) & known):
            if not (skills_dir / name).is_dir() or not dirs_equal(library / name, skills_dir / name):
                errors.append(f"skills/{name} が library/{name} とずれている。tools/build.py を実行する")
    elif not errors:
        index_path.write_text(index_text, encoding="utf-8")
        for name in sorted(present - expected):
            shutil.rmtree(skills_dir / name)
        for name in config["expose"]:
            shutil.rmtree(skills_dir / name, ignore_errors=True)
            shutil.copytree(library / name, skills_dir / name)

    if not errors:
        errors += check_links(plugin) + check_emoji(plugin) + check_banned(plugin) + check_personal(plugin) + check_structure(plugin) + check_actions(REPO / ".github" / "workflows")
    for e in errors:
        print(f"error: {e}", file=sys.stderr)
    if errors:
        return 1
    print(f"ok: {len(index['skills'])} skills indexed, exposed: {', '.join(config['expose']) or '(none)'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
