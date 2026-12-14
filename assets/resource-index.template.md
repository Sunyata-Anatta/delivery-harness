# 项目上传文件与产物登记索引

> 本文件是覆盖层指针（默认 `.delivery/resources.md`）解析的全局查找索引，统一登记 `.delivery/uploads/`、`.delivery/artifacts/`（保留产物与任务入口）以及可复用项目文档/材料。
> 宣称任何原件、文档或历史产物缺失，或请用户上传/重传前，**必须先读本索引**并复核对应槽位与项目目录；收到新上传文件或新增产物时，必须在同一批次内登记并写出明确的**简要内容与介绍**（不得只写文件名）。本文件不保存秘密值或敏感原件正文，不作为第二份活动状态，普通启动时不强制全量展开。

## 登记表

| ID | 类别 | 路径 | 简要内容与介绍 | 来源与时间范围 | 校验与大小 | 保留与状态 |
|---|---|---|---|---|---|---|
| {{RESOURCE_ID}} | {{RESOURCE_KIND}} | `{{RESOURCE_PATH}}` | {{BRIEF_CONTENT_SUMMARY}} | {{SOURCE_AND_COVERAGE}} | {{SHA256_AND_SIZE}} | {{RETENTION_AND_STATUS}} |

字段约定：
- 类别：`upload-original`（上传原件）、`artifact-retained`（长期保留产物）、`artifact-task`（任务产物目录或任务 README）、`project-doc`（可复用项目文档或正式夹具）。
- 简要内容与介绍：写清文件内容是什么、覆盖哪些关键字段/主题或范围、用于哪项工作，不得只填文件名或空洞占位。
- 校验与大小：单文件写 SHA-256（至少前 12 位或完整哈希）与字节数；任务目录写文件数及对应清单入口。
- 保留与状态：`active`（现行）、`retained`（长期保留）、`tmp`（临时可重建，登记清理条件）、`superseded-by <ID>`（已被替代）、`retired`（已退役或已按授权清理）。

## 重建与核对说明

若 `.delivery/resources.md` 缺失，或与 `.delivery/uploads/`、`.delivery/artifacts/` 现场文件不一致：
1. 先只读盘点 `.delivery/uploads/`、`.delivery/artifacts/` 与覆盖层声明的项目文档/证据目录（读取文件名、摘要、清单头与校验和，不把敏感原件正文直接粘贴进上下文）。
2. 为缺失条目补全登记行与准确的简要内容说明；必要时将历史已退役条目归档后替换当前索引，不丢失仍在用的原件与保留项指针。
3. 运行 `preflight.py` 检查 `q`，确认无未登记上传文件、无未登记产物、无缺失简介、无悬空路径且无秘密命中。
