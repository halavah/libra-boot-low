<a id="top"></a>
<div align="center">

# 🚀 Libra Boot Low

**将 YAML 配置与 Jinja2 模板转为 Spring Boot、Vue、SQL 和接口示例的代码生成器。**

[![PyPI](https://img.shields.io/pypi/v/libra-boot-low)](https://pypi.org/project/libra-boot-low/)
[![Python](https://img.shields.io/badge/Python-3.9+-blue)](https://www.python.org/)
[![Spring Boot](https://img.shields.io/badge/generates-Spring%20Boot-6DB33F)](https://spring.io/projects/spring-boot)
[![Vue](https://img.shields.io/badge/generates-Vue-42b883)](https://vuejs.org/)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

[English](README_EN.md) | **简体中文**

</div>

> **本文遵循开源说明规范**：结构与徽章按统一体例，徽章仅指向公开可访问资源，版本信息指向发布渠道动态页。

---

## 📖 目录

- [快速开始](#quick-start)
- [运行截图](#screenshots)
- [安装与源码](#installation)
- [生成模式](#modes)
- [产物与接入](#output)
- [配置与命令](#cli)
- [目录结构](#structure)
- [验证范围](#verification)
- [贡献指南](#contributing)
- [License](#license)
- [联系我们](#contact)
- [Star History](#star-history)
- [回到顶部](#back-to-top)

---

<a id="quick-start"></a>
## 🚀 快速开始

准备 Python 3.9 或更新版本。源码提供 Jinja2 模板和 YAML 配置；PyYAML 解析 YAML，Jinja2 渲染模板。以下命令建立隔离环境并安装这两项依赖：

```sh
git clone https://github.com/halavah/libra-boot-low.git
cd libra-boot-low
python3 -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python generator.py config/test/t1000.yml generated --dry-run
python generator.py config/test/t1000.yml generated
```
预览只列出计划文件，不写产物或报告；第二条生成命令将示例模块写入 `generated/test/t1000/`，并生成清单与 `output/` 运行报告。生成器不会执行 SQL 或启动应用。始终显式指定输出目录，CLI 默认位置位于仓库外。

### 桌面生成器（内测）

桌面应用内置 25 份 YAML。选择内置样例或自己的配置，指定空输出目录，再预览和确认生成。安装包随带 Python 生成器和模板。macOS ARM64 用 DMG，Windows x64 用 EXE，Ubuntu 24.04 x64 用 DEB。

需要本机构建、下载三端内测包或核对 SHA-256 时，使用 [桌面构建与验收说明](desktop/README.md)。

### 运行生成的 GUI

另准备 Node.js 22 或更新版本及其附带的 npm。在同一个已激活的 Python 环境中，从克隆的仓库根目录执行：

```sh
cd examples/gui-preview
npm ci
npm run generate
npm run dev
```

打开 `http://127.0.0.1:18780/`。示例以 `single` 模式生成业务域 `shop`、模块编码 `products`，字段为商品名称、商品编码、商品分类、售价、库存和上架状态。分类值为 1（数码配件）、2（生活用品）、3（办公文具）；上架状态为 0（下架）、1（上架）。内存中提供 12 条虚构商品。

页面支持查询、重置、分页、新增、编辑、详情、删除和上下架；重启开发服务会重置数据。导出按钮仅提示需要接入真实导出后端，不制造虚假的下载文件。

`npm run generate` 使用 `catalog.yml` 调用仓库自身的 Python 生成器；若命令行无法找到 Python，先将 `PYTHON` 环境变量设置为解释器路径。生成目录为 `examples/gui-preview/generated/`。Vite 直接导入生成的列表、新增／编辑、详情和 API 文件，截图页面没有另行手画；示例补齐必需的 `G-*` 宿主组件、HTTP 适配器及仅监听本机的内存接口。这是生成页面预览，不是生产后端或另一个生成器控制面板。预览适配器只覆盖该商品单表示例，其他模式需要相应的宿主组件和接口。

18780 端口须空闲，Ctrl+C 结束服务。`npm run build` 只验证编译并写入示例的 `dist/`；静态产物不包含开发接口，不能当作独立生产应用部署。


<a id="screenshots"></a>
## 🖼️ 运行截图

### macOS 安装与桌面生成器

![macOS DMG 挂载窗口，显示 Libra Boot Low 和 Applications](assets/screenshots/desktop-macos-dmg.jpg)

*打开 DMG 后，可将 Libra Boot Low 拖入 Applications。*

![从 macOS DMG 启动的 Libra Boot Low 桌面生成器](assets/screenshots/desktop-macos-generator.jpg)

*从同一份 DMG 启动的 Low，默认预选单表样例 t1000。*

### 生成的商品页面

以下为本地预览宿主中实际运行的 `shop/products` 生成页面。宿主控件与接口适配器由示例提供，商品均为虚构内存数据；截图未改写生成器模板或生成页面源码，不代表已验证真实数据库或生产接口。

![生成的商品列表](assets/screenshots/gui-products.png)
*生成的列表、查询条件、状态操作与分页。*

![生成的商品表单](assets/screenshots/gui-product-form.png)
*生成的新增／编辑表单，字段与校验来自 YAML 配置。*

<a id="installation"></a>
## 📦 安装与源码

源码：[GitHub](https://github.com/halavah/libra-boot-low) · [Gitee](https://gitee.com/halavah/libra-boot-low)，公开仓，主线 `master`。

文档：本篇直接写全 CLI 路径、GUI 预览命令、配置含义和限制；下方的配置示例可以直接复制，不要求先阅读其他文档。

| 渠道 | 状态 | 范围 |
|---|---|---|
| 克隆源码并安装 `requirements.txt` | 推荐，已在本地运行 | 包含模板及示例配置 |
| [PyPI](https://pypi.org/project/libra-boot-low/) | 已发布 | 当前 wheel 未包含模板和示例配置，不是完整生成路径 |
| [GitHub Releases](https://github.com/halavah/libra-boot-low/releases) | 发布渠道 | 以实际附件为准，不写死文件名或版本 |

版本以发布渠道为准；仅安装当前 PyPI wheel，不等于获得完整源码生成环境。

<a id="modes"></a>
## 🧩 生成模式

通过 `python generator.py --list-modes` 查看当前注册模式。

| 模式 | 用途 |
|---|---|
| `single` | 单表 |
| `single-with-file` | 单表与附件 |
| `multi-table` | 多张独立表 |
| `multi-table-with-file` | 多表与附件 |
| `master-detail` | 主从表 |
| `master-detail-with-file` | 主从表与附件 |
| `master-detail-modules` | 模块化明细 |
| `master-detail-modules-with-file` | 模块化明细与附件 |
| `master-details-tabs` | 主多明细页签 |
| `master-details-tabs-with-file` | 多明细页签与附件 |
| `master-details-tabs-dialog` | 页签弹窗 |
| `master-details-tabs-dialog-with-file` | 页签弹窗与附件 |
| `cloud-service` | 独立服务契约、模型及服务 |

<a id="output"></a>
## 📂 产物与接入

```text
generated/
├─ .manifest.json
└─ test/t1000/
   ├─ 00-inbox/               # 输入占位
   ├─ 01-design/              # 接口、数据库及界面说明
   ├─ 02-sql/                 # SQL 与演示数据
   ├─ 02-sql-scripts/         # SQL 辅助脚本
   ├─ 03-http/                # HTTP 请求示例
   ├─ 03-http-scripts/        # 请求与验证辅助脚本
   ├─ 04-server/              # Java 后端
   └─ 05-web/                 # Vue 页面与服务
```

实际结构随模式与配置变化。SQL 执行前必须审阅；代码需集成到目标工程，并配置数据库、鉴权、界面组件及按需运行时依赖。生成器不是独立部署平台。

<a id="cli"></a>
## ⌨️ 配置与命令

| 命令／参数 | 作用 |
|---|---|
| `python generator.py --list-modes` | 列出注册模式 |
| `python generator.py config/test/t1000.yml --validate` | 仅验证配置 |
| `python generator.py config/test/t1000.yml --list` | 列出配置模块 |
| `--module CODE` | 选择单个模块 |
| `--mode MODE` | 覆盖生成模式 |
| `--dry-run` | 不落盘预览 |
| `--update-index` | 重建 `config/index.json` |

`bash run.sh` 打开交互启动器；`bash run.sh --all` 生成全部索引模块，`bash run.sh --all --domain test` 将批次限制到 test 域。PowerShell 使用 `./run.ps1` 及对应参数。Python CLI 则直接接收配置文件和显式输出目录。

### 最小配置

保存为仓库根目录的 `shop.yml`，执行 `python generator.py shop.yml generated`：

```yaml
project:
  name: "电商演示"
  code: "shop"
  group: "com.example.shop"
modules:
  - name: "商品"
    code: "products"
    domain: "shop"
    mode: "single"
    fields:
      - {name: "name", label: "商品名称", type: "input", required: true}
      - {name: "sku", label: "商品编码", type: "input", required: true}
      - {name: "price", label: "售价", type: "decimal", required: true}
```

`project.name/code` 表示项目名称与编码；`group` 是 Java 包名前缀，默认 `com.libra`。每个模块填写 `name`、`code`、`domain`、`mode` 和相应的 `fields`，输出位置为 `{output}/{domain}/{code}`。字段包含标识 `name`、显示文字 `label` 和控件／数据类型 `type`，`required` 默认为 false。常用类型包括 `input`、`textarea`、`number`、`decimal`、`select`、`date`、`datetime`、`date-year`、`date-month`、`upload`；选择项按 `{label, value}` 填写。主从模式还需要相应的表结构，本篇最小配置明确只覆盖单表路径。

<a id="structure"></a>
## 🗂️ 目录结构

```text
generator.py        # CLI
module/             # Configuration, field building and generators
templates/          # Jinja2 templates, grouped by mode
config/test/        # Complete example configurations
tests/              # Configuration, renderer and output tests
run.sh / run.ps1    # Launchers
examples/gui-preview/ # Generated-page host and synthetic API
assets/screenshots/ # GUI screenshots
```

<a id="verification"></a>
## ✅ 验证范围

```sh
python -m pip install pytest
python -m pytest tests/ -q
```

本地已运行现有测试、单表实际生成及全部示例配置的 dry-run。除下述单表 GUI 预览外，未验证其他生成应用的编译、SQL 执行或部署后的端到端行为；生成物是待审阅代码，不是已验收运行的业务应用。

GUI 预览已通过生产构建，并另行检查生成的列表、筛选、表单校验、新增／编辑、详情及分页行为，接口为内存模拟实现；这些验证不能替代生成的 Java 服务、数据库、真实文件导出或生产鉴权测试。

<a id="contributing"></a>
## 🤝 贡献指南

获授权协作者从 `master` 创建功能分支，完成验证后提交 PR；公开仓也可先 Fork。保持提交范围明确，写清实际执行的命令及未运行检查。

配置、字段类型和模板调整应附带回归验证。运行现有测试及全部示例配置的 dry-run，检查预览不会生成产物或报告；模板改动还需审查实际生成文件，不对共享数据库执行演示 SQL。

<a id="license"></a>
## 📄 License

[MIT License](LICENSE)。

- ✅ 允许商业使用、修改、分发和私有使用。
- ⚠️ 在副本或实质性部分中保留版权与许可声明；第三方资源仍遵守各自许可。
- 不提供担保，作者不承担许可所述责任。

选择 MIT，便于开发者复用示例与工具，同时保留来源声明。

<a id="contact"></a>
## 📮 联系我们

维护者：[halavah](https://github.com/halavah)。

- [问题反馈](https://github.com/halavah/libra-boot-low/issues)
- [发布渠道](https://github.com/halavah/libra-boot-low/releases)：可通过 Watch → Custom → Releases 订阅发布。

<a id="star-history"></a>
## ⭐ Star History

如果项目对您有帮助，欢迎 Star 支持。

[![Star History](https://api.star-history.com/svg?repos=halavah/libra-boot-low&type=Date)](https://star-history.com/#halavah/libra-boot-low&Date)

<a id="back-to-top"></a>
## ⬆ 回到顶部

用 ❤️ 构建 | Made with ❤️

如果这个项目对您有帮助，欢迎给予 Star 支持。

[⬆ 回到顶部](#top)
