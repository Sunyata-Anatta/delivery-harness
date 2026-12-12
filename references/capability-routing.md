# 能力路由

按当前动作选择能力；先读运行时已暴露的名称、描述与来源，不预载技能正文。Skill、插件、MCP、CLI 是不同类型。默认零配置，已有能力能满足就复用；可选提供者缺失可降级，必需能力缺失则停在对应证据门。

## 选择顺序

1. 先筛任务、目录、语言、离线/数据边界、授权与兼容性；冲突约束不得被偏好覆盖。
2. 合格候选按当前用户选择 > 最具体目录绑定 > 项目 Resolver > 用户偏好 > profile 默认 > 新发现候选选择；同级不明确时只阻塞该选择。原生指令权限层级不变。
3. 只读取选中提供者的正文，验证真实调用。重名须解析来源与版本；disabled/冲突/未验证候选不自动提升默认。
4. 失败按已配置候选顺序回退，逐项重做约束与验证；不能降低必需能力验收。跨 Agent/主机重新解析工具与认证，旧主机成功不继承。

## 触发与分组

| 当前动作 | 能力候选组 |
|---|---|
| 查外部 spec、服务边界/功能/用法、一手资料/版本 | research |
| 读代码/实现/排错 | engineering |
| 测试/真实证据/审阅 | verification |
| 文档/表格/幻灯片/图片 | documents |
| 安装/部署/发布 | operations |
| 领域格式/专有工作流 | domain |

组只缩小候选集，不授权、不整组加载；profile 也不是流程或权限替代。启动只评估当前相关信号；无信号写无，节点、目录、配置、版本、失败或任务类型变化时重评。只有选择变化/失败/用户要求解释时输出一行：`能力 -> 提供者(类型/来源)；依据；回退/限制`。

## 文档查询：Context7

触发：查询外部库、框架、协议或服务的 spec/API 规范、能力边界、功能或使用方法；平台/宿主级规范（如 Agent Skills、Hooks）直接查官方页，不走本路由。Context7 自身的安装与配置步骤见[提供者目录](capability-catalog.md#context7)。允许联网和该数据传输时，必须先调用已可用的 Context7 能力，不必等用户再说“use context7”。先读项目自有 spec；其中涉及的外部事实再按本规则查询，不把私有规格上传。

方法：先发现已安装的 Context7 Skill、插件、MCP 或 CLI，复用可实际调用者，不因缺少同名 SKILL.md 就判定未安装。按[Context7 调用与安装](capability-catalog.md#context7)解析目标库/产品和版本，再检索相关文档。服务类别需先定位具体产品；只有会实质改变答案的歧义才澄清。

判据与证据：本次实际返回相关文档才算查询成功；调用失败、无匹配文档或版本不符一律记为未通过。记录产品/库 ID、版本范围、查询日期、实际调用结果和支持结论的官方文档链接；名称命中或安装成功不等于查到答案。涉及限制、额度、支持范围等事实，核对对应官方页面。

缺失或失败：**缺失**指未发现任何可调用的 Context7 提供者（Skill/插件、MCP/连接器、CLI），此时才查[官方仓库](https://github.com/upstash/context7)的安装方式。调用失败、无匹配文档、版本缺口，或因离线与数据边界受限而无法查询，属于**失败**：只说明原因并用获准的一手来源补证，不据此安装、不静默安装。两者都按[门控](gates.md)处理授权：新增全局配置、全局 CLI 安装或持久 MCP 注册一律单独授权，不静默安装；用户明确要求 Context7 成功作为验收时，保留该证据门未通过。

<a id="code-structure"></a>
## 代码结构查询：图谱

触发：要弄清代码的功能结构，即符号在哪里定义、谁调用谁、调用链与改动影响、模块依赖或整体架构。

动作：必须先用已暴露的代码图谱工具：codebase-memory（`search_graph` 找符号、`trace_path` 查调用方向与影响、`get_code_snippet` 读实现、`query_graph` 做复杂查询、`get_architecture` 看全局）或 codegraph（`codegraph_explore`）。两者都可用时按 Resolver 顺序，未配置时先用 codebase-memory。图谱定位后再定点读源码，不整文件扫读。索引缺失或过期时先建立或刷新索引，再用一个已知符号核对结果。

回退：只有三种情形改用 grep、glob 等文本搜索：查字符串字面量、报错文本、配置值或非代码文件；两种图谱工具都不可调用，或索引不能在既有授权内建立；图谱结果对当前问题不足。回退时在回复或证据里写一行 `代码结构 -> 文本搜索；原因：<三种情形之一>`。

判据：结构结论来自图谱查询结果，并经定点源码核对；图谱与当前源码或测试冲突时，以源码和测试为准并刷新索引。

边界：图谱工具会把代码送出本机或运行时时，按数据边界核对授权，不满足就回退本地文本搜索并写明原因。安装或注册图谱 MCP 属于全局配置变更，按[提供者目录](capability-catalog.md#代码图谱)单独授权。本条没有机械检查，回退行是唯一的可见证据；第二次违反时按[H5](hard-constraints.md#h5)升级。

<a id="doc-compaction"></a>
## 文档无损压缩：doc-context-compaction

触发：[收敛触发](context-lifecycle.md#triggers)命中且存在结构性历史膨胀（接入已有长文档、节点结束、交接、重复事实、`state.md` 超 80 行或 5120 字节 / 5 KiB、`process.md` / 证据摘要 / 产物 README 超软预算，或活跃台账、变更记录、过程日志、基线、经验或导航达到 `>= 15 KiB` 或 `>= 150` 行），或用户显式请求无损压缩与分片归档（如 `/doc-context-compaction`）。常规未超预算状态更新、无变化文档及将规则或证据改写为电报体速记的压缩不触发。

动作：属于 `documents` 能力组的可选专长 Skill；调用前先核对运行时已暴露的 Skill 列表与项目覆盖层/Resolver，不预载正文、不假定本机已安装。本地已安装且可达时按需读取其 `SKILL.md`，执行热点与 `#anchor` 审计、A/B/C/D 分片与相对链接重写及 `verify_compaction.py` 校验，并全程服从 [context-lifecycle.md](context-lifecycle.md) 安全边界：未提交、未跟踪或无 Git 的工作树文件先按二进制保存工作树原字节与 SHA-256（不用 `git show HEAD:` 替代工作树原文）；保持 `state.md` 的 H3 三句话、H4 授权/作用域、已用/占用/剩余额度、未关闭门、未知结果、在途任务、恢复入口与围栏机读块（如 ```` ```preflight ````）完整；不改写已冻结的 `archive/` 或 `history/` 目录；先写其他文档、最后切换唯一 state，并运行 [preflight](preflight.md)；纯无损压缩不新增无关证据编号或无根据升级基线版本。

缺失或失败：**缺失**指当前运行时未发现可调用的 `doc-context-compaction` Skill 且覆盖层无可用本地入口；此时不阻塞收敛、不静默安装、不编造安装来源或命令。只有项目覆盖层或 Resolver 声明了经核实来源时，才可按[提供者目录](capability-catalog.md#doc-context-compaction)与[门控](gates.md)单独请求安装授权；未知来源保持未安装。**失败或环境受限**（Skill 已安装但脚本或 Python 不可用、非 Git 工作区或文档结构不兼容）同样直接回退，不据此重装。任一回退均输出一行：`文档压缩 -> 内置收敛流程（context-lifecycle）；原因：<本地未安装 doc-context-compaction | 调用失败/环境受限：...>`，随后直接按 [context-lifecycle.md](context-lifecycle.md#procedure) 执行内置无损分片/归档与校验（审计体积与外部 `#anchor`、先存工作树原字节快照与 SHA-256 及历史说明、外移已关闭历史并重写相对链接与锚点、核验零事实丢失/链接可达/未改规则前缀、运行 `preflight.py`），如实记录校验限制且不得宣称已运行 `doc-context-compaction`。仅当用户明确将实际运行该 Skill 列为必需验收条件时保持该验收门未关闭。

判据：原文 SHA-256、ID/版本号/SHA/规则与机读块、相对链接与外部锚点、`preflight.py` 全部通过，分别报告压缩前后默认读取字节与物理行；重复执行且无变化时保持零差异。

## 配置与提供者

[配置合同](routing-configuration.md) 定义 profile、目录覆盖、候选顺序和新技能接入；沿用覆盖层 Resolver，详情过长才移到唯一 `routing.md`，不另造执行器。

| 能力 | 类型与安装来源 | 降级 |
|---|---|---|
| Ponytail | 插件/Skill；DietrichGebert/ponytail | 最小实现人工审查 |
| Caveman | Skill/插件；JuliusBrussee/caveman | 简洁沟通 |
| Humanizer | Skill；blader/humanizer | 人工编辑非中文正文 |
| Humanizer-ZH | Skill；op7418/humanizer-zh | 人工编辑中文正文 |
| Context7 | Skill/插件/MCP/CLI；upstash/context7 | 按上方查询规则说明缺口后核对官方文档 |
| 文档解析 / book-to-skill | 工具/Skill；维护者见目录 | 关键页核对 |
| codebase-memory | MCP 配套 Skill；DeusData/codebase-memory-mcp | codegraph；仍不可用时按上方回退情形用文本搜索 |
| codegraph | MCP；以运行时暴露的工具与来源为准 | codebase-memory；仍不可用时按上方回退情形用文本搜索 |
| doc-context-compaction | Skill；以运行时已发现或覆盖层声明的已核实来源为准 | 按[文档无损压缩](#doc-compaction)写明回退行后改用内置 [context-lifecycle](context-lifecycle.md) 流程 |

中文正文 -> humanizer-zh；非中文正文 -> humanizer；混合文本按段落分别路由。只处理事实核对后的正文，代码、日志、证据、引用保真；中文目标缺失只人工编辑，不静默转通用 Humanizer。

仅在确需安装或调用细节时读[提供者目录](capability-catalog.md)相应小节。安装前请求授权：仅当授权同时覆盖目标、动作类别与配置范围时才复用，新增全局配置或持久注册一律单独授权，不静默安装。未知来源保持未安装，不编造命令。能力范围、数据、持久性或费用变化过门；配置变更不扩大授权。
