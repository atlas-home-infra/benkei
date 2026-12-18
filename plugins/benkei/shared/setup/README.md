# 外部ツールのセットアップ

skill が使う外部ツールと、OS ごとの導入方法。導入済みかは [check_tools.py](check_tools.py) で確かめる。

```bash
python3 check_tools.py              # 全ツール
python3 check_tools.py drawio gh    # 指定したものだけ
```

Windows では `python3` の代わりに `py -3` を使う。

| ツール | 使う skill | 必須か |
| --- | --- | --- |
| [python](#python) | route-skill、write-docs、write-pr | 必須 |
| [git](#git) | write-pr、review-changes、write-release、troubleshoot-* | 必須 |
| [gh](#gh) | write-pr、review-changes、verify-changes、write-release、troubleshoot-build | GitHub 連携時 |
| [rg](#rg) | explore、decide-* | 推奨（無ければ grep 等で代替） |
| [task](#task) | implement-repo-commands | Taskfile を使うとき |
| [make](#make) | implement-repo-commands | Makefile を使うとき |
| [uv](#uv) / [pnpm](#pnpm) | implement-repo-commands | 対象リポジトリが使う場合 |
| [drawio](#drawio) | write-docs | 図を書くとき |
| [plantuml / dot / mmdc](#plantuml--dot--mmdc) | write-docs | 既存の図がその形式のとき |
| [tla（java + tla2tools.jar）](#tla) | verify-workflow | TLA+ で検証するとき |
| [lean（elan・lake）](#lean) | verify-equation | Lean 4 で証明するとき |
| [gitleaks / osv-scanner / semgrep / trivy](#セキュリティ-scanner) | scan-source、scan-dependency、scan-infrastructure | 対象の種類に合うものだけ |
| [ruff / eslint](#静的解析) | implement-* | 分岐や入れ子を調べるとき |
| [node / cargo / go / java / dotnet](#言語の実行環境) | verify-logic | TypeScript・Rust・Go・Java・C# を検証するとき |

## python

Python 3.10 以上。benkei の script は標準ライブラリだけで動く。

| OS | 導入 |
| --- | --- |
| Windows | `winget install Python.Python.3.12` |
| macOS | `brew install python` |
| Linux | `sudo apt install python3`（各ディストリのパッケージ管理） |

## git

| OS | 導入 |
| --- | --- |
| Windows | `winget install Git.Git` |
| macOS | `xcode-select --install` または `brew install git` |
| Linux | `sudo apt install git` |

## gh

導入後に `gh auth login` で認証する。

| OS | 導入 |
| --- | --- |
| Windows | `winget install GitHub.cli` |
| macOS | `brew install gh` |
| Linux | [公式の手順](https://github.com/cli/cli/blob/trunk/docs/install_linux.md) |

## rg

| OS | 導入 |
| --- | --- |
| Windows | `winget install BurntSushi.ripgrep.MSVC` |
| macOS | `brew install ripgrep` |
| Linux | `sudo apt install ripgrep` |

## drawio

draw.io Desktop の CLI で `.drawio` を SVG・PNG に書き出す。実行ファイルの場所が OS で異なるため、コマンドには `check_tools.py drawio` が返したパスを使う。

| OS | 導入 | 実行ファイル |
| --- | --- | --- |
| Windows | `winget install JGraph.Draw` | `%ProgramFiles%\draw.io\draw.io.exe` |
| macOS | `brew install --cask drawio` | `/Applications/draw.io.app/Contents/MacOS/draw.io` |
| Linux | [Releases](https://github.com/jgraph/drawio-desktop/releases) の `.deb`・`.rpm`・AppImage、または `sudo snap install drawio` | `drawio` |

- 画面のない Linux（サーバー・CI・コンテナ）では `xvfb-run -a <drawio> ...` で実行する（`sudo apt install xvfb`）。root で動かすコンテナでは `--no-sandbox` も付ける。
- PowerShell ではパスを `& "C:\Program Files\draw.io\draw.io.exe" -x ...` のように呼ぶ。

## plantuml / dot / mmdc

既存の図がこれらの形式のときだけ使う。新しく図を書くときは draw.io を使う。

| ツール | Windows | macOS | Linux |
| --- | --- | --- | --- |
| plantuml | [公式の jar](https://plantuml.com/download)（Java が必要） | `brew install plantuml` | `sudo apt install plantuml` |
| dot（Graphviz） | `winget install Graphviz.Graphviz` | `brew install graphviz` | `sudo apt install graphviz` |
| mmdc（Mermaid CLI） | `npm install -g @mermaid-js/mermaid-cli`（Node.js が必要。全 OS 共通） | 同左 | 同左 |

## tla

TLA+ の検査器 TLC は Java で動く `tla2tools.jar` に入っている。Java 11 以上が必要。

| OS | Java の導入 |
| --- | --- |
| Windows | `winget install EclipseAdoptium.Temurin.21.JDK` |
| macOS | `brew install --cask temurin` |
| Linux | `sudo apt install openjdk-21-jdk-headless` |

`tla2tools.jar` は [tlaplus のリリース](https://github.com/tlaplus/tlaplus/releases) から、プロジェクトで決めたバージョンを取得する。置き場所は次のどちらか（`check_tools.py tla` はこの順に探す）。

- 環境変数 `TLA2TOOLS_JAR` にパスを設定する。
- 対象プロジェクトの `formal/tla/.tools/tla2tools.jar` に置き、`.tools/` を `.gitignore` に入れる。

仕様を書くときは VS Code の拡張「TLA+」（`tlaplus.vscode-ide`）も使える。

## lean

Lean 4 は elan（ツールチェーン管理）で入れる。バージョンは各プロジェクトの `lean-toolchain` が決め、elan が自動で取得する。

| OS | 導入 |
| --- | --- |
| Windows（PowerShell） | `curl -O --location https://raw.githubusercontent.com/leanprover/elan/master/elan-init.ps1` の後 `powershell -ExecutionPolicy Bypass -f elan-init.ps1` |
| macOS | `brew install elan-init`、または下の Linux と同じ |
| Linux | `curl https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh -sSf \| sh` |

```bash
cd formal/lean
lake exe cache get   # mathlib のビルド済みキャッシュを取得（初回は時間がかかる）
lake build
```

エディタは VS Code の拡張「Lean 4」（`leanprover.lean4`）を使う。

## 言語の実行環境

verify-logic の言語別の道具（Hypothesis・fast-check・proptest）は、各プロジェクトの開発用依存として入れる。ここでは実行環境だけを入れる。

| ツール | Windows | macOS | Linux |
| --- | --- | --- | --- |
| node（Node.js LTS） | `winget install OpenJS.NodeJS.LTS` | `brew install node` | [公式の手順](https://nodejs.org/en/download/package-manager) または nvm |
| cargo（Rust） | `winget install Rustlang.Rustup` | `curl https://sh.rustup.rs -sSf \| sh` | 同左 |
| go | `winget install GoLang.Go` | `brew install go` | [公式の手順](https://go.dev/doc/install) |
| java（JDK） | [tla](#tla) の Java と同じ | 同左 | 同左 |
| dotnet（.NET SDK） | `winget install Microsoft.DotNet.SDK.8` | `brew install --cask dotnet-sdk` | [公式の手順](https://learn.microsoft.com/dotnet/core/install/linux) |

nightly が必要な道具（Miri・cargo-fuzz）は `rustup toolchain install nightly --component miri` で入れる。

## task

Go Task を導入する。環境によって実行ファイル名が `go-task` の場合は、コマンド例の `task` を読み替える。

| OS | 導入 |
| --- | --- |
| Windows | `winget install Task.Task` |
| macOS | `brew install go-task` |
| Linux | [公式の手順](https://taskfile.dev/docs/installation) でディストリビューションに合う方法を選ぶ |

## make

GNU Make を導入する。Windows には標準で入っていないため、Make が使えない環境では Go Task を使う。

| OS | 導入 |
| --- | --- |
| Windows | `winget install GnuWin32.Make` |
| macOS | `xcode-select --install`（または `brew install make`。後者は `gmake`） |
| Linux | `sudo apt install make`（ディストリビューションのパッケージマネージャー） |

## uv

| OS | 導入 |
| --- | --- |
| Windows | `winget install astral-sh.uv` |
| macOS | `brew install uv` |
| Linux | [公式のスタンドアロンインストーラー](https://docs.astral.sh/uv/getting-started/installation/#standalone-installer) |

## pnpm

対象リポジトリの `packageManager` に指定があれば、そのバージョンに合わせる。

| OS | 導入 |
| --- | --- |
| Windows | [公式の Windows 向け手順](https://pnpm.io/installation#on-windows) |
| macOS | [公式の macOS・Linux 向け手順](https://pnpm.io/installation#on-posix-systems) |
| Linux | [公式の macOS・Linux 向け手順](https://pnpm.io/installation#on-posix-systems) |

## 静的解析

既存の lint の実行コマンドと設定を優先する。以下は対象ファイルだけを調べる例。ESLint の TypeScript 検査には、プロジェクトの TypeScript 用パーサー設定を使う。

| 言語 | 実行例 | 見る点 |
| --- | --- | --- |
| Python | `uv run ruff check --select C901,PLR0912 <file.py>` | 経路の数と分岐の多さ |
| TypeScript | `pnpm exec eslint --rule 'complexity: warn' --rule 'max-depth: warn' <file.ts>` | 経路の数と入れ子の深さ |

- Ruff は Windows・macOS・Linux 共通で、uv 管理のプロジェクトなら `uv add --dev ruff` で導入できる。一時的な実行は [Ruff の導入手順](https://docs.astral.sh/ruff/installation/) にある `uvx ruff` を使える。
- ESLint は Windows・macOS・Linux 共通で、pnpm 管理のプロジェクトなら `pnpm add -D eslint` で導入できる。TypeScript 用の設定は [typescript-eslint の手順](https://typescript-eslint.io/getting-started/) を参照する。Windows で実行例の規則指定を PowerShell 以外のシェルに渡す場合は、そのシェルの引用符に合わせる。
- `check_tools.py ruff eslint` は PATH と、ESLint は作業ディレクトリの `node_modules/.bin` も調べる。uv の仮想環境に入れた Ruff は `uv run ruff --version` で調べる。

## セキュリティ scanner

scan-source、scan-dependency、scan-infrastructure が使う。対象の種類に合うものだけ入れる。

| ツール | 対象 | Windows | macOS | Linux |
| --- | --- | --- | --- | --- |
| gitleaks | secret | `winget install Gitleaks.Gitleaks` | `brew install gitleaks` | `brew install gitleaks`（Homebrew）、または [Releases](https://github.com/gitleaks/gitleaks/releases) の実行ファイル |
| osv-scanner | 依存 | `winget install Google.OSVScanner` | `brew install osv-scanner` | `brew install osv-scanner`（Homebrew）、または [Releases](https://github.com/google/osv-scanner/releases) の実行ファイル |
| semgrep | SAST | `pipx install semgrep` | `brew install semgrep` | `pipx install semgrep` |
| trivy | IaC・コンテナ設定 | `winget install AquaSecurity.Trivy` | `brew install trivy` | [公式の手順](https://trivy.dev/latest/getting-started/installation/) |

Releases から実行ファイルを入れるときは、同じページのチェックサムで検証する。

scanner は版を固定して入れる。配布元が乗っ取られた例として、trivy の v0.69.4 の実行ファイルと、Docker Hub の 0.69.5・0.69.6 のイメージには不正なコードが入っていた（[GHSA-69fq-xp46-6x23](https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23)）。新しい版は公開から 2 週間たち、勧告が出ていないものを選ぶ。Releases から入れるときはファイル名に版を入れて取得し、`pipx install semgrep==<版>` のように版を指定する。パッケージ管理（winget・brew）で入れたときは、導入後に `<tool> --version` で版を記録し、更新するときは上の基準で版を選び直す。
