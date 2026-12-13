# Handoff Prompt

> Replace this file in place on every update to the sole active state (default `.delivery/state.md`), never append history. Its prompt block can be copied and pasted directly into a new session or another agent. Facts remain anchored to the sole active state and live verification; this file neither expands authority nor replaces state or source evidence.

## Handoff metadata

- State reference: `{{ACTIVE_STATE_PATH}}` (updated: `{{STATE_REVISION_AND_TIME}}`)
- Active node: `{{ACTIVE_NODE_AND_STATUS}}`
- Recovery entry: `{{RECOVERY_ENTRY}}`

## Copy-pasteable handoff prompt

```text
Use delivery-harness to continue this project's current work.
First read the project instructions, overlay ({{OVERLAY_PATH}}), and sole active state ({{ACTIVE_STATE_PATH}}) per the rules, emit the startup receipt, and re-probe live Git and environment facts instead of assuming historical statements remain current.

Current progress: {{CURRENT_PROGRESS}}
Single next target and criteria: {{NEXT_ACTION_AND_CRITERIA}}
Verified facts and key paths: {{VERIFIED_FACTS_AND_PATHS}}
Authority boundary: {{AUTHORITY_AND_NOT_COVERED}}
Risks, blockers, and notes: {{RISKS_BLOCKERS_AND_NOTES}}
```
