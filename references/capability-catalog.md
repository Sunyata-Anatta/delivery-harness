# 能力提供者目录

只读已选提供者的小节。安装与更新命令使用前查当前一手文档；既有授权按范围复用。

## Ponytail

用途：减少不必要的依赖、抽象、文件和代码。它不替代需求分析、TDD、安全和真实证据门。

优先检查是否已安装。官方插件源为 `DietrichGebert/ponytail`。Codex 插件安装示例：

```bash
codex plugin marketplace add DietrichGebert/ponytail
codex plugin add ponytail@ponytail
```

Claude Code 中分两次执行：

```text
/plugin marketplace add DietrichGebert/ponytail
/plugin install ponytail@ponytail
```

OpenClaw 可用 `clawhub install ponytail`。Hermes 可用：

```bash
hermes plugins install DietrichGebert/ponytail --enable
```

安装插件可能同时启用 Hook。先阅读插件清单和 Hook，再信任并重启运行时。若只需要指令层，按运行时安装独立 `ponytail` Skill，接受没有常驻 Hook 的差异。

调用名称以运行时列表为准。常见形式：

```text
$ponytail:ponytail ultra
$ponytail ultra
/ponytail ultra
```

验证：让它审查一个小改动，确认建议减少非必要实现，同时保留验证、安全和错误处理。

## Caveman

用途：压缩沟通和 Token，不负责减少实现范围。官方源为 `JuliusBrussee/caveman`。

Codex 的独立 Skill 安装示例：

```bash
npx skills add JuliusBrussee/caveman -a codex
```

Claude Code 插件安装示例：

```bash
claude plugin marketplace add JuliusBrussee/caveman
claude plugin install caveman@caveman
```

OpenClaw 的官方项目提供专用安装器。不要直接执行未经查看的远程脚本。先克隆或下载固定版本，阅读 `INSTALL.md` 和安装脚本，运行 `--dry-run`，获全局配置授权后再按其 `--only openclaw` 路径安装。

调用名称以运行时列表为准：

```text
$caveman full
/caveman full
```

验证：同一技术问题的回答明显变短，但命令、错误文本、验收证据和安全警告保持完整。

## Humanizer

用途：完成事实核对后，清理 README、交接文档和对外说明中的机械表达。通用 Humanizer 官方源为 `blader/humanizer`；中文专用 Humanizer-ZH 来源为 `op7418/humanizer-zh`。

文本语言路由是硬规则：

```text
中文正文 -> humanizer-zh
非中文正文 -> humanizer
混合文本按段落拆分后分别路由
```

先查看当前运行时能发现的名称。目标 Skill 缺失时，给出上表对应的安装来源和方法，安装前请求授权；不静默安装。`humanizer-zh` 不可用或未获授权时，中文正文只能人工编辑，不得回退到通用 `humanizer`。代码、命令、结构化数据、日志、法律原文、证据和引用始终不进入 Humanizer。

跨 Agent Skills CLI 安装示例：

```bash
npx skills add blader/humanizer --global
npx skills add op7418/humanizer-zh --global
```

Claude Code 也可使用插件：

```text
/plugin marketplace add blader/humanizer
/plugin install humanizer@humanizer
```

常见调用形式：

```text
$humanizer:humanizer 优化 README.md，只编辑最终稿，不改变事实和命令。
/humanizer:humanizer 优化 README.md，只编辑最终稿，不改变事实和命令。
```

运行时没有插件命名空间时使用 `$humanizer` 或 `/humanizer`。验证时比较前后事实、数字、链接、命令和范围，任何信息损失都应回退。

## Context7

用途与触发见[文档查询路由](capability-routing.md)。官方源：[upstash/context7](https://github.com/upstash/context7)，本小节命令核实于 2026-10-12；执行安装前仍核对当前官方说明及宿主支持。

覆盖边界：以库/框架/服务文档为主；平台或宿主级规范（如 Agent Skills、Hooks）不作为该类必需提供者，一律以官方页为准，未收录不计为能力缺口。

**已有能力优先**：Context7 可通过 Skill/插件、MCP/连接器或 CLI 提供；先发现当前工具，读取所选 Skill（若有），不重复安装。MCP 先用 `resolve-library-id` 传公开产品/库名与具体问题，再用返回的精确 `libraryId` 调 `query-docs`。仅当本会话已有解析结果、且用户给出的 `/org/project` 或版本 ID 与之逐字一致时，才可省略解析；否则一律先解析；指定版本必须匹配返回的可用版本，不猜 ID，无匹配版本时披露缺口。每次查询聚焦一个概念，遵守工具调用上限。

CLI 对应命令（已安装时直接用 `ctx7`）：

```text
ctx7 library <name> <query>
ctx7 docs <libraryId> <query>
```

**缺少能力时**：先从官方仓库及其安装链接确定当前 Agent 支持的方式，核对包/发布者、版本、许可证、依赖、配置范围、认证、数据传输、费用与回滚；不能把任意同名包当官方实现。官方入口不可达时搜索并交叉核实，来源仍不明则不执行。官方 `npx ctx7 setup` 可配置 CLI + Skills 或 MCP，需 Node.js 18 或更高，会进入 OAuth、生成 API key，**默认写入用户级/全局位置**（如 `~/.claude/skills`、`~/.agents/skills` 与 Agent 配置），只有 `--project` 才限于当前项目；它不是只读或零安装查询。缺失指未发现任何可调用提供者；调用失败、无匹配文档或版本不符属失败，不算缺失。实际选项以当时官方文档和帮助为准。

安装授权：既有授权**同时覆盖目标、动作类别与配置范围**时按 [gates.md](gates.md) 复用并验证；否则给出具体安装方案并请求授权，不静默安装。新增全局配置、全局 CLI 安装或持久 MCP 注册属权限门范畴，一律单独授权；账号登录、凭据、付费未获覆盖时暂停该副作用，继续独立的获准查询。不要把密钥写进提示词、命令输出或证据。`npx ctx7 remove` 用于撤销 setup；若另装了全局 CLI，卸载该包需单独核对授权。更新前保留可恢复的配置/安装备份。

**验证与边界**：重新发现工具，实际完成一次解析和文档查询，并与相关官方页面核对，登记 ID、版本、日期、来源和限制。只发送必要的公开名称与问题，不发送凭据、私有代码/规格或个人数据。未收录、版本缺口、认证/网络/额度失败须说明原因，按路由规则补查官方页；不把某次环境失败固化为工具普遍不可用，也不把检索片段当作完整规范或服务支持承诺。

## 文档解析

用途：PDF 与项目图片先本地提取再送模型，省下把整页像素和原始布局喂给模型的 token。分工原则：**提取用 OCR，理解用模型**。需要逐字保真的文本（证据、引用、命令、日志）禁用视觉模型代读，因为视觉模型会在难读处猜测改写。

路由按材料类型：

```text
遇到 PDF 或项目图片材料
  -> pdf-inspector 分类：文本型 / 扫描型
     文本型 -> LiteParse 转 Markdown，按需截取相关页与章节送模型
     扫描型 -> PaddleOCR 提取文本，片段化送模型
  项目图片（截图、照片、图表含字）-> PaddleOCR
  整本书要当长期知识 -> book-to-skill 转技能，一次转换长期复用
  小文档（几页）-> 直接读，不解析
```

- 官方源：pdf-inspector（firecrawl/pdf-inspector，Rust 库，无 OCR）、LiteParse（run-llama/LiteParse）、PaddleOCR（PaddlePaddle/PaddleOCR）、book-to-skill（virgiliojr94/book-to-skill）。核实于 2026-08-18。
- 授权边界：pdf-inspector 与 LiteParse 可项目级安装；PaddleOCR 依赖重（框架级），全局安装必须先授权；book-to-skill 是技能安装，按统一流程走。
- 验证：同一 PDF 取一页，对比直接读与解析后送入的 token 量与文本完整性；OCR 用已知文字图片核验逐字准确率。
- 降级：工具缺失时模型直接读关键页；逐字保真场景没有 OCR 时人工核对，不交给视觉模型。
- 重选条件：解析丢失关键信息（表格、公式、版面）或实测 token 节省不显著时回到直接阅读。

## 代码图谱

代码图谱是结构化代码发现能力，不是项目事实源。何时必须使用图谱见[代码结构查询](capability-routing.md#code-structure)；codebase-memory 与 codegraph（`codegraph_explore`）都可承担。典型调用顺序：

```text
search_graph -> trace_path -> get_code_snippet -> 普通文本搜索补缺
```

`search_graph` 找符号，`trace_path` 查调用方向和影响，`get_code_snippet` 读取目标实现。索引缺失或过期时先重建，再验证关键结果。字面量、错误文本、配置和非代码文件仍用普通搜索。配套指令卡 `codebase-memory` Skill 提供决策矩阵与坑位表，安装 MCP 前先读，确认工具面与项目需要匹配。

如项目决定采用 `DeusData/codebase-memory-mcp`，先检查其当前发布、校验和、许可证、遥测、写入位置和运行时配置。推荐下载固定版本安装包并核对 SHA-256。也可在明确授权后使用：

```bash
npm install -g codebase-memory-mcp
codebase-memory-mcp install
```

该操作会安装全局程序并修改 Agent 的 MCP 或规则配置，必须先授权。安装后重启 Agent，索引目标仓库，再用 `search_graph` 和 `trace_path` 验证。图谱回答与源码冲突时，以当前源码和测试为准。

<a id="doc-context-compaction"></a>
## doc-context-compaction

用途：对持续增长的 Markdown 台账、变更记录、过程日志、基线与导航索引做无损结构分片与原文快照归档，降低启动/索引上下文占用；不负责把正文改写为电报体速记（那是 `caveman` 类压缩的职责）。触发与边界见[文档无损压缩](capability-routing.md#doc-compaction)。

先发现本地是否已有 `doc-context-compaction` Skill；典型流程为 `audit_docs.py` 审计热点与外部 `#anchor` -> 参照 `references/patterns.md` 的 A/B/C/D 模式做确定性分片与相对链接重写 -> `verify_compaction.py` 校验快照/前缀/多集/链接 -> 运行 [preflight](preflight.md)。在 Delivery Harness 下必须遵守 [context-lifecycle.md](context-lifecycle.md#procedure) 优先约束：对含未提交改动、未跟踪或无 Git 的工作树文件，先按二进制保存工作树原字节与 SHA-256（不用 `git show HEAD:` 替代工作树原文），并保持唯一 `state.md` 最后切换及安全字段与机读块完整。

本地缺失处理：本目录不内置公开远程安装源；严禁静默安装，也严禁编造仓库地址或安装命令。仅当项目覆盖层或 Resolver 声明了经核实来源时，才可按[项目特有能力](#项目特有能力)与[门控](gates.md)单独请求安装授权；否则保持未安装并写明回退行，直接执行内置 [context-lifecycle.md](context-lifecycle.md#procedure)。

验证与重审：核对原文/快照 SHA-256、ID/版本多集一致、冻结规则前缀未变、相对链接与外部锚点可达、`preflight.py` 通过，并分别报告压缩前后默认读取字节与物理行；环境受限或结构不兼容时回退内置流程。

## 项目特有能力

项目可以在覆盖层加入特有 Skill 或插件。先写能力卡，再决定是否安装：

```text
名称与用途：
触发信号：
来源、版本与许可证：
运行时与安装范围：
数据、网络、遥测和凭据边界：
调用方式：
验证命令或样例：
失败降级：
卸载与回滚：
重审条件：
```

选择规则：

1. 现有能力足够时不新增。
2. 只从维护者资料核对安装和权限，不把搜索摘要当安装说明。
3. 先项目级、临时或只读试用，再考虑全局和持久安装。
4. 含 Hook、MCP、浏览器登录态、远程执行脚本、外发数据或秘密的能力必须单独授权。
5. 安装后必须运行发现测试和一个代表性任务。
6. 无法验证、来源不明或收益不足时保持未安装，并记录降级路径。
