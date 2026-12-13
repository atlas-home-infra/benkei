#!/usr/bin/env python3
"""層ごとの scan を実行し、secret の値を含まない検出結果と実行状況を JSON 行で出す。

使い方: python3 run_scan.py <source|dependency|infrastructure> [対象ディレクトリ] [--offline]
出力:   1 行 1 件の JSON。type は status（実行状況）、finding（検出結果）、usage（依存の使用箇所）。
導入済みの scanner と対象ファイルを調べ、実行するものを自動で選ぶ。
scanner の生の出力は、所有者だけが読める一時ディレクトリに書き、終了時に消す。
scanner の標準出力と標準エラー出力は読み捨てる。
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", "vendor", ".venv", "venv", "dist", "build", "target", "__pycache__"}
LOCKFILES = {
    "package-lock.json", "pnpm-lock.yaml", "yarn.lock", "poetry.lock", "uv.lock", "Pipfile.lock", "requirements.txt",
    "Cargo.lock", "go.sum", "Gemfile.lock", "composer.lock", "pom.xml", "gradle.lockfile",
}
MANIFESTS = {
    "package.json", "pyproject.toml", "requirements.txt", "Cargo.toml", "go.mod", "pom.xml",
    "build.gradle", "Gemfile", "composer.json", "setup.py", "setup.cfg", "Pipfile",
}
SOURCE_EXT = {".py", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".go", ".rs", ".rb", ".java", ".kt", ".php", ".cs", ".scala"}
IAC_EXT = {".tf", ".yaml", ".yml", ".bicep"}
IGNORE_FILES = {
    "source": [".gitleaks.toml", ".gitleaksignore", ".semgrepignore"],
    "dependency": [".osv-scanner.toml", "osv-scanner.toml"],
    "infrastructure": [".trivyignore", ".trivyignore.yaml", "trivy.yaml"],
}
MAX_USAGE = 20


def emit(obj: dict) -> None:
    print(json.dumps(obj, ensure_ascii=False), flush=True)


def status(layer: str, aspect: str, tool: str, state: str, reason: str = "") -> None:
    emit({"type": "status", "layer": layer, "aspect": aspect, "tool": tool, "state": state, "reason": reason})


def finding(layer: str, aspect: str, tool: str, **fields) -> None:
    emit({"type": "finding", "layer": layer, "aspect": aspect, "tool": tool, **fields})


def walk(root: Path):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            yield Path(dirpath) / name


def rel(path: Path, root: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return str(path)


def mask(value: str) -> str:
    return "****" + value[-4:] if len(value) >= 20 else "****"


def run(cmd: list[str], ok_codes: tuple[int, ...], env_extra: dict | None = None) -> str:
    """実行して問題がなければ空文字、失敗なら理由を返す。出力は読み捨てる。"""
    try:
        done = subprocess.run(cmd, capture_output=True, timeout=1800, env={**os.environ, **(env_extra or {})})
    except FileNotFoundError:
        return "実行ファイルが見つからない"
    except subprocess.TimeoutExpired:
        return "30 分で終わらなかった"
    return "" if done.returncode in ok_codes else f"終了コード {done.returncode}"


def load(path: Path):
    if not path.is_file() or path.stat().st_size == 0:
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def missing(layer: str, aspect: str, tool: str) -> bool:
    if shutil.which(tool):
        return False
    status(layer, aspect, tool, "未実行", "未導入。導入手順は shared/setup/README.md の「セキュリティ scanner」")
    return True


def scan_gitleaks(root: Path, tmp: Path) -> None:
    layer, aspect, tool = "source", "secret", "gitleaks"
    if missing(layer, aspect, tool):
        return
    out = tmp / "gitleaks.json"
    err = run([tool, "detect", "--source", str(root), "--report-format", "json", "--report-path", str(out), "--no-banner"], (0, 1))
    data = None if err else load(out)
    if err or (data is None and out.exists()):
        return status(layer, aspect, tool, "失敗", err or "出力が空")
    for f in data or []:
        finding(layer, aspect, tool, rule=f["RuleID"], file=f["File"], line=f["StartLine"], severity="",
                message="", commit=(f.get("Commit") or "")[:8], secret=mask(f.get("Secret", "")))
    status(layer, aspect, tool, "実行済")


def scan_semgrep(root: Path, tmp: Path) -> None:
    layer, aspect, tool = "source", "SAST", "semgrep"
    if missing(layer, aspect, tool):
        return
    out = tmp / "semgrep.json"
    cmd = [tool, "scan", "--metrics=off", "--config", "p/default", "--json", "--output", str(out), "--quiet", str(root)]
    err = run(cmd, (0, 1), {"SEMGREP_SEND_METRICS": "off", "SEMGREP_ENABLE_VERSION_CHECK": "0"})
    data = None if err else load(out)
    if err or data is None:
        return status(layer, aspect, tool, "失敗", err or "出力が空")
    for r in data.get("results", []):
        finding(layer, aspect, tool, rule=r["check_id"], file=rel(Path(r["path"]), root), line=r["start"]["line"],
                severity=r["extra"].get("severity", ""), message="")
    errors = len(data.get("errors", []))
    status(layer, aspect, tool, "一部" if errors else "実行済", f"解析エラー {errors} 件" if errors else "")


def fixed_version(vuln: dict) -> str:
    for a in vuln.get("affected", []):
        for r in a.get("ranges", []):
            for e in r.get("events", []):
                if "fixed" in e:
                    return e["fixed"]
    return ""


def name_re(name: str) -> str:
    return "[-_.]".join(re.escape(p) for p in re.split(r"[-_.]", name))


def usage_patterns(name: str, ecosystem: str) -> list[str]:
    e = re.escape
    eco = ecosystem.lower()
    if eco == "pypi":
        return [rf"^\s*(import|from)\s+{e(name.lower().replace('-', '_'))}\b"]
    if eco == "npm":
        return [rf"""['"]{e(name)}(/[^'"]*)?['"]"""]
    if eco == "go":
        return [rf'"{e(name)}(/[^"]*)?"']
    if eco == "crates.io":
        mod = e(name.replace("-", "_"))
        return [rf"\b{mod}::", rf"extern\s+crate\s+{mod}\b"]
    if eco == "rubygems":
        return [rf"""require\s+['"]{e(name)}(/[^'"]*)?['"]"""]
    if eco == "maven":
        return [rf"\b{e(name.split(':')[0])}\b"]
    return [rf"\b{e(name)}\b"]


def scan_osv(root: Path, tmp: Path, offline: bool) -> None:
    layer, aspect, tool = "dependency", "既知脆弱性", "osv-scanner"
    if missing(layer, aspect, tool):
        return
    if not any(p.name in LOCKFILES for p in walk(root)):
        return status(layer, aspect, tool, "未実行", "ロックファイルがない")
    out = tmp / "osv.json"
    extra = ["--offline"] if offline else []
    err = run([tool, "scan", "source", "-r", str(root), "--format", "json", "--output", str(out), *extra], (0, 1))
    if err:
        err = run([tool, "--format", "json", "--output", str(out), "-r", str(root), *extra], (0, 1))
    data = None if err else load(out)
    if err or data is None:
        return status(layer, aspect, tool, "失敗", err or "出力が空")
    packages: dict[tuple[str, str], str] = {}
    rows = []
    for res in data.get("results", []):
        lock = rel(Path(res["source"]["path"]), root)
        for pkg in res.get("packages", []):
            p = pkg["package"]
            packages[(p["name"], p["ecosystem"])] = p.get("version", "")
            for v in pkg.get("vulnerabilities", []):
                rows.append((lock, p, v))
    direct = direct_dependencies(root, {n for n, _ in packages})
    for lock, p, v in rows:
        finding(layer, aspect, tool, rule=v["id"], file=lock, line=None,
                severity=(v.get("database_specific") or {}).get("severity", ""), message="",
                package=p["name"], version=p.get("version", ""), fixed=fixed_version(v), direct=p["name"] in direct)
    emit_usage(root, packages)
    status(layer, aspect, tool, "実行済", "パッケージ名と版を OSV の API へ送った" if not offline else "")


def direct_dependencies(root: Path, names: set[str]) -> set[str]:
    found: set[str] = set()
    regexes = {n: re.compile(rf"(?<![\w.-]){name_re(n)}(?![\w.-])", re.IGNORECASE) for n in names}
    for path in walk(root):
        if path.name in MANIFESTS:
            text = path.read_text(encoding="utf-8", errors="replace")
            found |= {n for n, rx in regexes.items() if rx.search(text)}
    return found


def emit_usage(root: Path, packages: dict[tuple[str, str], str]) -> None:
    compiled = {k: [re.compile(p) for p in usage_patterns(*k)] for k in packages}
    counts = {k: 0 for k in packages}
    for path in walk(root):
        if path.suffix not in SOURCE_EXT or path.stat().st_size > 1_000_000:
            continue
        for number, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            for key, patterns in compiled.items():
                if counts[key] < MAX_USAGE and any(p.search(line) for p in patterns):
                    counts[key] += 1
                    emit({"type": "usage", "package": key[0], "file": rel(path, root), "line": number, "text": line.strip()[:160]})


def scan_trivy(root: Path, tmp: Path) -> None:
    layer, aspect, tool = "infrastructure", "設定ミス", "trivy"
    if missing(layer, aspect, tool):
        return
    if not any(p.suffix in IAC_EXT or p.name.startswith(("Dockerfile", "Containerfile")) for p in walk(root)):
        return status(layer, aspect, tool, "未実行", "インフラの設定ファイルがない")
    out = tmp / "trivy.json"
    err = run([tool, "config", "--format", "json", "--output", str(out), str(root)], (0,))
    data = None if err else load(out)
    if err or data is None:
        return status(layer, aspect, tool, "失敗", err or "出力が空")
    for r in data.get("Results", []):
        for m in r.get("Misconfigurations") or []:
            finding(layer, aspect, tool, rule=m["ID"], file=r["Target"], line=(m.get("CauseMetadata") or {}).get("StartLine"),
                    severity=m.get("Severity", ""), message=m.get("Title", ""))
    status(layer, aspect, tool, "実行済")


def main(argv: list[str]) -> int:
    offline = "--offline" in argv
    args = [a for a in argv if a != "--offline"]
    layers = ("source", "dependency", "infrastructure")
    if not args or args[0] not in layers or len(args) > 2 or (len(args) == 2 and not Path(args[1]).is_dir()):
        print(f"使い方: run_scan.py <{'|'.join(layers)}> [対象ディレクトリ] [--offline]", file=sys.stderr)
        return 2
    sys.stdout.reconfigure(encoding="utf-8")
    layer, root = args[0], Path(args[1] if len(args) == 2 else ".").resolve()
    for name in IGNORE_FILES[layer]:
        if (root / name).is_file():
            status(layer, "除外設定", name, "除外あり", f"{name} により、一部が scan の対象外になっている可能性がある")
    tmp = Path(tempfile.mkdtemp(prefix="scan-"))
    try:
        if layer == "source":
            scan_gitleaks(root, tmp)
            scan_semgrep(root, tmp)
        elif layer == "dependency":
            scan_osv(root, tmp, offline)
        else:
            scan_trivy(root, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
