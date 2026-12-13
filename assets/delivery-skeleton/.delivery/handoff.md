# Handoff 提示词

> 本文件在每次更新唯一活动状态（默认 `.delivery/state.md`）时原位替换，不追加历史；内容可直接整份复制粘贴给新会话或另一位 Agent。所有事实仍以唯一活动状态与现场复核为准，本文件不扩大授权，也不替代状态文件或原始证据。

## 交接元数据

- 对应状态：`{{ACTIVE_STATE_PATH}}`（更新：`{{STATE_REVISION_AND_TIME}}`）
- 当前节点：`{{ACTIVE_NODE_AND_STATUS}}`
- 恢复入口：`{{RECOVERY_ENTRY}}`

## 可直接粘贴的 Handoff 提示词

```text
请使用 delivery-harness 接续本项目的当前工作。
首先按规则读取项目指令、覆盖层（{{OVERLAY_PATH}}）与唯一活动状态（{{ACTIVE_STATE_PATH}}），先输出启动回执并重新核查当前 Git 与环境事实，不要直接把历史陈述当成现行事实。

当前进度：{{CURRENT_PROGRESS}}
唯一目标与下一步：{{NEXT_ACTION_AND_CRITERIA}}
已核验事实与关键路径：{{VERIFIED_FACTS_AND_PATHS}}
授权边界：{{AUTHORITY_AND_NOT_COVERED}}
风险、阻塞与注意事项：{{RISKS_BLOCKERS_AND_NOTES}}
```
