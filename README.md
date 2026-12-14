# Delivery Harness

[中文](README.md) | [English](README.en.md)

当前版本：**2026.12.13.2**。使用日期版本，规范值随 [SKILL.md](SKILL.md) 分发；此前载荷未声明数字版本。

`delivery-harness` 是面向多阶段交付的 Agent Skill：在已有授权内持续推进，以当前项目状态、真实证据和明确门控决定下一步。专业 Skill、MCP 和 CLI 负责具体工作，Harness 负责目标、授权、状态与验证的一致性。

## 如何加载

启动只需要短入口、`SKILL.md` 与选定语言的核心。详细执行、安装、发布和提供者说明，走到对应动作时再读。

| 层 | 内容 | 何时读取 |
|---|---|---|
| 原生启动块 | 回执格式、未知事实待探测、核心入口 | 新会话首次工具前 |
| 单语言核心 | 唯一活动状态、动作路由、始终有效的边界 | Skill 调用时 |
| 动作规则 | 节点、证据、提交、部署、排错 | 对应事件发生前 |
| 提供者与项目详情 | 安装方法、Resolver、历史证据 | 当前选择确实需要时 |

`language=auto|zh|en` 按显式选择、项目会话锁定、消息主语言、界面语言判定；代码和日志不触发切换。只读一种语言的核心和参考。英文使用 [English core](references/en/core.md)。

软预算按 `o200k_base` 计 Harness 自身文本：启动块 ≤250 tokens，SKILL + 单语言核心 ≤1000，活动状态 ≤600，覆盖层启动摘要 ≤450，普通启动合计 ≤2300。宿主已注入的技能目录、工具清单与其他全局规则另计；预算不承诺整场对话的节省比例或旧内容自动卸载。详见 [预算与验证合同](references/runtime-installation.md)。

## 接入项目

| 场景 | 做法 |
|---|---|
| 临时问答、小任务 | 会话内执行，不创建状态目录 |
| 新项目 | PROJECTMAP 导引、默认唯一状态、覆盖层与资源槽；目录按实际内容建立 |
| 已有治理项目 | 先盘点并记录规约差异，适配唯一状态、写入方与恢复方法；验收后从当前节点继续 |
| 受限运行时 | 使用显式调用，登记缺失的预注入能力 |
| 自举开发 | 当前安装基线治理候选修改；新版本验证后才同步 |

`.delivery/state.md` 与 `.delivery/handoff.md` 默认进入版本控制；明确的隐私偏离需登记恢复与验证方式。`.delivery/handoff.md` 在每次更新唯一活动状态时原位替换，保存可直接复制粘贴给新会话或另一位 Agent 的交接提示词（软预算约 4 KiB），不扩大授权，也不占用 `state.md` 的 80 行或 600 token 启动预算。`uploads/`、`artifacts/`、`debug/` 默认忽略；使用 [资源登记索引模板](assets/resource-index.template.md) 维护 `.delivery/resources.md`，统一登记上传原件、保留产物及可复用文档的路径、**简要内容与介绍**、来源、校验和与保留状态，宣称缺失或请用户上传前先查该索引与对应槽位。首次接入按 [安全初始化](references/project-initialization.md) 使用 [完整骨架](assets/delivery-skeleton.template.md) 和 [覆盖层模板](assets/project-overlay.template.md)，已有内容增量合并。

[PROJECTMAP 模板](assets/project-map.template.md) 提供目录骨架及“任务触发→入口→章节”导引，不保存进度或递归载入链接。按 [资源归档](references/execution.md#resource-storage) 将 demo、图片、文档、语音、视频放入 `artifacts/<task>/tmp/` 或 `retained/`；沙盒成果先复制到项目并验证，保留项登记恢复入口。长期规格、正式证据报告和 fixture 留在项目语义目录。规则、overlay 与 README 只增量接入所需指针，重复初始化应无新差异。

执行中按 [规约检查](references/execution.md#project-conformance) 核对动作、范围、授权和验收；节点转换、规则/路径变化或验证失败时展开对应原文。发现偏离先修复复验，在已有授权内继续；必要决策、权限或证据缺失才暂停受影响动作。已读且未变的规则复用，不靠反复全文载入保证遵守。

本仓库自身的 `.delivery/` 保存合法的自举开发状态、计划、测试与审阅，按公开分发边界留在本地。伴随案例研究有独立目标与记录，只通过结论引用关联。

采用[文档生命周期](references/context-lifecycle.md)控制下游项目增长：每次状态更新检查[收敛触发](references/context-lifecycle.md#triggers)，state 只保留安全续行信息（≤80物理行、尽量≤5 KiB）；process 是约30行的过程索引；证据摘要约50行；产物 README 约30行。80 行遵循 H3，其他体量为软目标。替换前保留原字节并校验 SHA-256，默认按需读历史；未知结果、授权次数、在途任务和恢复入口不能因整理丢失。已有项目原位适配，无新事实则零差异。结构性膨胀触发收敛时，按[能力路由](references/capability-routing.md#doc-compaction)优先调用本地已安装的 `doc-context-compaction`，缺失或失败时写明原因并直接回退内置[文档生命周期](references/context-lifecycle.md)流程，不静默安装。

新模板在 `assets/` 及 `assets/en/`，仅有对应内容时使用。仓库文档合同检查：`python3 -m unittest discover -s tests -v`；检查链接/锚点、双语资源、状态副本与四项载荷结构。它不证明真实运行时已安装，也不要求下游项目为纯文档整理运行应用全量测试。

## 能力分组与路由

查询外部库/框架/服务 spec、功能或用法时，按 [Context7 查询规则](references/capability-routing.md)先调用现有 Context7；平台级规范直接查官方页。提供者缺失才查官方来源；调用失败或无匹配属失败，只补一手来源、不据此安装。授权按[门控](references/gates.md)：仅当授权同时覆盖目标、动作与配置范围时才复用；新增全局配置、全局 CLI 安装或持久注册一律单独授权。项目自有 spec 先本地读取，不上传私有内容。

候选组为 `research`、`engineering`、`verification`、`documents`、`operations`、`domain`；组只缩小选择范围，不整组加载正文。`profile=auto|research|develop|review|document|operate` 调整候选顺序，不扩大权限。

先筛任务、目录、语言、离线、数据和授权约束，再按“当前用户选择 > 最具体目录绑定 > 项目 Resolver > 用户偏好 > profile > 新候选”选择。只读取所选提供者；失败按已配置顺序回退，缺失必需能力保持证据门失败。Skill、插件、MCP、CLI 分别记录来源与验证。

配置沿用项目覆盖层 Resolver；长表可移到唯一 `.delivery/routing.md`，覆盖层保留指针。新技能经过来源/兼容性检查和小任务验证后加入候选，无需修改 Harness 核心。临时选择不自动变成全局默认，同名来源冲突不能静默选择。换 Agent 后重新验证工具与认证。

例如，为某个子目录绑定离线审阅能力：

| 条件 | 必需能力 | 有序候选 | 验证/回退 |
|---|---|---|---|
| packages/api/** | review | 已验证本地 reviewer Skill > 人工审阅 | 找出已知缺陷；均不满足则阻塞审阅门 |

完整字段、接入步骤与限制见 [能力路由](references/capability-routing.md) 和 [配置合同](references/routing-configuration.md)。

## 安装与调用

运行时 Skill 载荷只有四项，完整复制到目标名为 `delivery-harness` 的目录：

```text
SKILL.md       语言选择与核心入口
agents/        Codex 界面元数据
assets/        状态、覆盖层、项目地图和原生启动块模板
references/    单语言核心、动作规则与运行时说明
```

`README.md`、`README.en.md` 是仓库说明文件；`.gitattributes`、`.gitignore` 是版本化仓库基础设施。这四份随仓库发布，不属于运行时 Skill 载荷。`.git/`、开发状态、测试、原始日志和机器配置不随技能分发。

| 运行时 | 常用用户级安装面 | 显式调用 |
|---|---|---|
| Codex | `$HOME/.agents/skills/delivery-harness` | `$delivery-harness` |
| Claude Code | `$HOME/.claude/skills/delivery-harness` | `/delivery-harness` |
| Hermes Agent | `$HOME/.hermes/skills/delivery-harness` | `/delivery-harness`；CLI 可用 `hermes chat --skills delivery-harness` 预载 |
| OpenClaw / 其他 Agent Skills 主机 | 运行时声明的安装器或目录 | 按原生帮助确认 |

需要预注入时，将 [AGENTS.md 启动块](assets/AGENTS.block.template.md)、[CLAUDE.md 启动块](assets/CLAUDE.block.template.md) 或 [其他入口块](assets/restricted-runtime-entry.block.template.md) 写入实际生效的原生指令面；保留其他用户规则，只替换同名标记块。安装目录存在、隐式调用元数据和完整启动合同是不同条件。

没有预注入时，显式冷调用允许先读 Skill 和核心，再输出回执，再用业务工具；该结果不能计为“回执先于所有工具”的预注入通过。不同运行时的路径、信任、优先级和卸载方式见 [运行时合同](references/runtime-installation.md)。

## 硬约束与格式化

过程规则以[硬约束](references/hard-constraints.md) H1–H6 落地，每条配一个[机械预检](references/preflight.md)检查（j–o），另有检查 p 守卫 `.delivery/handoff.md` 的同步、无未填占位与脱敏，检查 q 守卫 `.delivery/resources.md` 中上传原件与产物的登记、内容简介与路径可达，失败即停：证据只登记门结论、变更、根因并按日计数；同一改动复审最多 2 轮，第 3 轮须负责人点名；状态文件以「三句话」开头、写完整句子、编号带含义、不超过 80 行；授权写明适用范围，新任务不继承；没有检查的规则第二次被违反就升级为带检查的硬约束；除非明确要求，多任务用分离头指针的 worktree 沿主线开发，不开新分支。规则修订登记在[决策模板](assets/decisions.template.md)的 D 编号下，规则表只引用编号。对长/远程后台命令，参见[超时探测与自动恢复](references/debugging.md#stall-recovery)及只读探针 `references/stall_probe.py`，用前置超时边界、只读子会话定时探测与按副作用分级的自动恢复防止静默卡死。

[格式化流程](references/formatting.md)给出固定版本的 npx 调用、单独的格式化提交、测试标记差异扫描、[行长守卫模板](assets/line-length-guard.test.template.mjs)、回归失败分类与跨机器 tree 哈希核对；`tests/test_hard_constraints.py` 用示例仓库演示每项检查先失败、修正后通过。

## 验证、更新与边界

更新前备份完整旧载荷与入口；更新后比较精确文件集合及逐文件哈希，再做结构检查、真实显式调用和全新会话验证。清理废弃文件前核对目标范围，不能只覆盖新文件便宣称集合一致。

每个声称预注入有效的运行时至少验证 5 次全新会话：回执先于首工具、实际加载来源正确、真实任务成功；另测冷调用、缺失能力与规则冲突。结构测试、文件存在、退出码 0 都不能单独证明这些行为。不可达运行时及账号/托管面分别登记未验证。

恢复时只读取当前状态摘要和所需来源。收到新证据先登记回执；提交、全局安装、外发、部署与发布按各自动作类别核对授权。独立审阅发现必须修复重审；审阅后交付物改变使旧审阅失效。Markdown 规则依赖 Agent 遵循，确定性阻断仍应由宿主权限与实际执行入口提供。

执行细则见 [节点合同](references/execution.md)、[门控](references/gates.md) 与 [Agent/模板职责](references/agent-config.md)。通用技能不保存项目秘密或机器事实；诊断默认不落盘，归档前脱敏。
