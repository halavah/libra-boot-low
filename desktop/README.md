# Libra Boot Low 桌面生成器

Libra Boot Low 从 YAML 生成 Spring Boot、Vue、SQL 和接口示例。桌面版用 MyGo 提供原生窗口，通过 Vue 界面调用随包的 Python 生成器。应用自带模板和 25 份内置样例，默认选中单表样例 t1000。选择配置和空输出目录后，可以先预览文件计划，再确认生成。

![macOS DMG 挂载窗口](../assets/screenshots/desktop-macos-dmg.jpg)

*用 Finder 打开的 macOS ARM64 内测 DMG。*

![从同一 DMG 启动的桌面应用](../assets/screenshots/desktop-macos-generator.jpg)

*应用运行时显示默认样例 t1000。*

## 选择安装包

| 目标 | 内测包 | 运行要求 |
|---|---|---|
| macOS ARM64 | DMG | Apple Silicon Mac。打开 DMG，将应用拖入 Applications |
| Windows x64 | NSIS EXE | Windows x64 与 WebView2 运行时 |
| Ubuntu 24.04 x64 | DEB | Ubuntu 24.04 x64、GTK 3、WebKitGTK 4.1 和系统 glibc |

内测批次从 GitHub Actions 的 Artifacts 区下载。一个平台目录内包含安装包、`SHA256SUMS` 和 `verification.json`。下载安装包可能需要登录 GitHub 并具有仓库读取权限。 [已验收的三端内测批次](https://github.com/halavah/libra-boot-low/actions/runs/46336177957)

## 本机构建与验包

在**完整 Git 工作树的仓库根目录**执行。准备 Git、Python 3.11、Go 1.27.3、Node.js 22 和 npm。MyGo 0.10.0 由桌面 Go 模块锁定。构建按 Git 跟踪文件归档模板，并核对样例清单。每个平台在对应系统和架构上构建完整包。

- macOS 需要 Xcode 命令行工具、`hdiutil` 和 `codesign`。
- Windows 通过 NSIS 制作 EXE，已有 NSIS 时直接使用。验包会静默安装并尝试卸载测试程序，请在干净测试机或虚拟机运行。
- Ubuntu 24.04 构建机需要 `libgtk-3-0t64`、`libwebkit2gtk-4.1-0` 和 `dpkg-deb`。

### macOS ARM64 和 Ubuntu 24.04 x64

```bash
python3.11 -m venv .venv
.venv/bin/python -m pip install -r desktop/requirements-build.txt pytest
(cd desktop/web && npm ci --registry=https://registry.npmjs.org)
PYTHONUTF8=1 .venv/bin/python -m pytest tests/ -q
PYTHONUTF8=1 .venv/bin/python desktop/build.py build
PYTHONUTF8=1 .venv/bin/python desktop/build.py verify
```

### Windows x64

先在 PowerShell 用 `python --version` 确认 Python 3.11。

```powershell
python -m venv .venv
$env:PYTHONUTF8 = '1'
.\.venv\Scripts\python.exe -m pip install -r desktop/requirements-build.txt pytest
Push-Location desktop/web
npm ci --registry=https://registry.npmjs.org
Pop-Location
.\.venv\Scripts\python.exe -m pytest tests/ -q
.\.venv\Scripts\python.exe desktop/build.py build
.\.venv\Scripts\python.exe desktop/build.py verify
```

原始安装包在 `desktop/dist/` 的平台目录。验包通过后，安装包和回执写入 `desktop/build/artifacts/`。

## 在 GitHub Actions 构建三端

1. 打开 GitHub Actions 的 `Desktop packages`，选择 `Run workflow`，从 `master` 启动。核对运行详情中的源码完整提交。
2. 等待 macOS ARM64、Windows x64、Ubuntu 24.04 x64 三项结束。每项独立运行 Python 回归、构建和包内生成检查。
3. 在同一次运行详情下载三个平台的 Artifacts。核对各 `verification.json` 中的提交、平台、文件名和 SHA-256。

[桌面工作流](../.github/workflows/desktop.yml) · [构建脚本](build.py)

## 验收安装包

macOS 用 `shasum -a 256`，Ubuntu 用 `sha256sum`，Windows 用 PowerShell 的 `Get-FileHash -Algorithm SHA256 -LiteralPath` 计算安装包摘要。计算值应同时匹配 `SHA256SUMS` 与 `verification.json`。三端内测回执应指向同一个完整提交，并记录干净的构建工作树。

包内检查在源码目录外运行。25 份随包 YAML 应与源码一致。用包内 t1000 预览时，产物和报告保持零写入。确认生成后，43 个样例文件应与源码输出一致，生成清单另行记录。macOS 通过挂载 DMG 检查，Windows 通过静默安装 EXE 检查，Ubuntu 通过解包 DEB 检查。

真实窗口在各平台单独验收。安装后切换内置样例、选择空目录、预览并生成。核对输出数量、文件与报告，记录系统和安装包摘要。已有 macOS 真实窗口证据。Windows 和 Ubuntu 的真实窗口待目标机验收。
