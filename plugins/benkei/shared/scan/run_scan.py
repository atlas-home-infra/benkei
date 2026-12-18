#!/usr/bin/env python3
"""層ごとの scan を実行し、secret の値を含まない検出結果と実行状況を JSON 行で出す。

使い方: python3 run_scan.py <source|dependency|infrastructure> [対象ディレクトリ] [--offline]
出力:   1 行 1 件の JSON。type は status（実行状況）か finding（検出結果）。
導入済みの scanner と対象ファイルを調べ、実行するものを自動で選ぶ。
scanner の生の出力は、所有者だけが読める一時ディレクトリに書き、終了時に消す。
scanner の標準出力と標準エラー出力は読み捨てる。
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

# 対象のファイルを探すときに省く。scanner 自身も既定で見ない場所だけにする。
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__"}
LOCKFILES = {
    "package-lock.json", "pnpm-lock.yaml", "yarn.lock", "poetry.lock", "uv.lock", "Pipfile.lock", "requirements.txt",
    "pdm.lock", "bun.lock", "Cargo.lock", "go.sum", "go.mod", "Gemfile.lock", "composer.lock", "pom.xml",
    "gradle.lockfile", "buildscript-gradle.lockfile", "packages.lock.json", "mix.lock", "pubspec.lock",
}
IAC_EXT = {".tf", ".tfvars", ".yaml", ".yml", ".json", ".bicep"}
IGNORE_FILES = {
    "source": [".gitleaks.toml", ".gitleaksignore", ".semgrepignore"],
    "dependency": [".osv-scanner.toml", "osv-scanner.toml"],
    "infrastructure": [".trivyignore", ".trivyignore.yaml", "trivy.yaml"],
}


def emit(**fields) -> None:
    print(json.dumps(fields, ensure_ascii=False), flush=True)


def has_file(root: Path, match) -> bool:
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        if any(match(Path(n)) for n in filenames):
            return True
    return False


def execute(layer: str, aspect: str, tool: str, args: list[str], out: Path, ok: tuple[int, ...],
            env: dict | None = None, note: str = "", partial=lambda data: ""):
    """scanner を実行して JSON を返す。実行できなければ status を出して None を返す。
    partial は、一部しか読めなかったときの理由を返す。note は、実行済に添える理由。"""
    def status(state: str, reason: str = "") -> None:
        emit(type="status", layer=layer, aspect=aspect, tool=tool, state=state, reason=reason)

    if not shutil.which(tool):
        return status("未実行", "未導入。導入手順は shared/setup/README.md の「セキュリティ scanner」")
    try:
        done = subprocess.run([tool, *args], capture_output=True, timeout=1800, env={**os.environ, **(env or {})})
    except subprocess.TimeoutExpired:
        return status("失敗", "30 分で終わらなかった")
    except OSError as e:
        return status("失敗", f"起動できなかった（{type(e).__name__}）")
    if done.returncode not in ok:
        return status("失敗", f"終了コード {done.returncode}")
    if not out.is_file() or out.stat().st_size == 0:
        return status("失敗", "出力が空")
    try:
        data = json.loads(out.read_text(encoding="utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return status("失敗", "出力を UTF-8 の JSON として読めない")
    reason = partial(data)
    status("一部" if reason else "実行済", reason or note)
    return data


def finding(layer: str, aspect: str, tool: str, rule: str, file: str, line, severity: str = "", message: str = "", **extra) -> None:
    emit(type="finding", layer=layer, aspect=aspect, tool=tool, rule=rule, file=file, line=line,
         severity=severity, message=message, **extra)


def rel(path: str, root: Path) -> str:
    """scanner によって絶対パスと root からの相対パスが混ざるので、root からの相対パスにそろえる。"""
    if not os.path.isabs(path):
        return os.path.normpath(path)
    try:
        return os.path.relpath(path, root)
    except ValueError:  # Windows でドライブが違う
        return os.path.join("<対象の外>", os.path.basename(path))


def mask(value: str) -> str:
    """失効させる値を区別できるよう、32 文字以上の値だけ末尾 4 文字を残す。"""
    return "****" + value[-4:] if len(value) >= 32 else "****"


def scan_source(root: Path, tmp: Path) -> None:
    # dir は作業ツリー（未コミットを含む）、git はコミット済みの履歴を見る。
    if not (root / ".git").exists():
        emit(type="status", layer="source", aspect="secret（履歴）", tool="gitleaks", state="未実行",
             reason="対象が git リポジトリの最上位ではない")
    for mode, aspect in [("dir", "作業ツリー")] + ([("git", "履歴")] if (root / ".git").exists() else []):
        out = tmp / f"gitleaks-{mode}.json"
        for f in execute("source", f"secret（{aspect}）", "gitleaks",
                         [mode, "--report-format", "json", "--report-path", str(out), "--no-banner", str(root)],
                         out, (0, 1)) or []:
            finding("source", f"secret（{aspect}）", "gitleaks", f["RuleID"], rel(f["File"], root), f["StartLine"],
                    commit=(f.get("Commit") or "")[:8], secret=mask(f.get("Secret", "")))
    out = tmp / "semgrep.json"
    data = execute("source", "SAST", "semgrep",
                   ["scan", "--metrics=off", "--config", "p/default", "--json", "--output", str(out), "--verbose", str(root)],
                   out, (0, 1), {"SEMGREP_SEND_METRICS": "off", "SEMGREP_ENABLE_VERSION_CHECK": "0", "PYTHONUTF8": "1"},
                   note="規則を Semgrep の registry から取得した。コードは送っていない",
                   partial=semgrep_partial)
    for r in (data or {}).get("results", []):
        finding("source", "SAST", "semgrep", r["check_id"], rel(r["path"], root), r["start"]["line"],
                r["extra"].get("severity", ""))


def semgrep_partial(data: dict) -> str:
    """解析エラーと、サイズ超過などで読まなかったファイルを数える。除外設定によるものは除外ありで別に出す。"""
    skipped = [p for p in (data.get("paths") or {}).get("skipped", []) if "ignore" not in p.get("reason", "")]
    return "、".join(f"{label} {n} 件" for label, n in (("解析エラー", len(data.get("errors", []))), ("読まなかったファイル", len(skipped))) if n)


def fixed_versions(vulns: list[dict], package: str) -> str:
    """このパッケージの修正版を、系列ごとにすべて返す。どれに上げるかは判定 agent が選ぶ。
    GIT の範囲の fixed はコミットなので除く。"""
    return ",".join(dict.fromkeys(
        e["fixed"] for v in vulns for a in v.get("affected", []) if (a.get("package") or {}).get("name", package) == package
        for r in a.get("ranges", []) if r.get("type") in ("SEMVER", "ECOSYSTEM") for e in r.get("events", []) if "fixed" in e))


def scan_dependency(root: Path, tmp: Path, offline: bool) -> None:
    if not has_file(root, lambda p: p.name in LOCKFILES):
        return emit(type="status", layer="dependency", aspect="既知脆弱性", tool="osv-scanner", state="未実行", reason="既知のロックファイルが見つからなかった")
    out = tmp / "osv.json"
    data = execute("dependency", "既知脆弱性", "osv-scanner",
                   ["scan", "source", "-r", str(root), "--format", "json", "--output", str(out), *(["--offline", "--download-offline-databases"] if offline else [])],
                   out, (0, 1), note="脆弱性のデータベース全体を取得して照合した。ロックファイルにない推移的依存は調べていない"
                   if offline else "パッケージ名と版を OSV の API へ送った")
    # 同じ脆弱性の別名（CVE・GHSA・PYSEC）は groups で 1 件にまとめる。
    for res in (data or {}).get("results", []):
        for pkg in res.get("packages", []):
            vulns = {v["id"]: v for v in pkg.get("vulnerabilities", [])}
            for g in pkg.get("groups") or [{"ids": [i]} for i in vulns]:
                ids = g["ids"]
                finding("dependency", "既知脆弱性", "osv-scanner", ",".join(ids), rel(res["source"]["path"], root), None,
                        g.get("max_severity", ""), package=pkg["package"]["name"], version=pkg["package"].get("version", ""),
                        fixed=fixed_versions([vulns[i] for i in ids if i in vulns], pkg["package"]["name"]))


def scan_infrastructure(root: Path, tmp: Path) -> None:
    if not has_file(root, lambda p: p.suffix in IAC_EXT or p.name.startswith(("Dockerfile", "Containerfile"))):
        return emit(type="status", layer="infrastructure", aspect="設定ミス", tool="trivy", state="未実行", reason="インフラの設定ファイルが見つからなかった")
    out = tmp / "trivy.json"
    data = execute("infrastructure", "設定ミス", "trivy", ["config", "--format", "json", "--output", str(out), str(root)], out, (0,))
    for r in (data or {}).get("Results", []):
        for m in r.get("Misconfigurations") or []:
            finding("infrastructure", "設定ミス", "trivy", m["ID"], rel(r["Target"], root), (m.get("CauseMetadata") or {}).get("StartLine"),
                    m.get("Severity", ""), m.get("Title", ""))


def main(argv: list[str]) -> int:
    offline = "--offline" in argv
    args = [a for a in argv if a != "--offline"]
    if not args or args[0] not in IGNORE_FILES or len(args) > 2 or (len(args) == 2 and not Path(args[1]).is_dir()):
        print(f"使い方: run_scan.py <{'|'.join(IGNORE_FILES)}> [対象ディレクトリ] [--offline]", file=sys.stderr)
        return 2
    sys.stdout.reconfigure(encoding="utf-8")
    layer, root = args[0], Path(args[1] if len(args) == 2 else ".").resolve()
    for name in IGNORE_FILES[layer]:
        if (root / name).is_file():
            emit(type="status", layer=layer, aspect="除外設定", tool=name, state="除外あり",
                 reason=f"{name} により、一部が scan の対象外になっている可能性がある")
    tmp = Path(tempfile.mkdtemp(prefix="scan-"))
    try:
        {"source": lambda: scan_source(root, tmp), "dependency": lambda: scan_dependency(root, tmp, offline),
         "infrastructure": lambda: scan_infrastructure(root, tmp)}[layer]()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
