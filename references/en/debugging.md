# Autonomous Debugging and Recovery

Read this file when a node, command, result, or verification fails. The goal is to recover within existing authority and reduce unnecessary user intervention.

## Fixed flow

```text
failure -> reproduce -> classify -> diagnose safely -> recover -> reverify -> continue
```

1. Check the original action's side effects, remaining authority and in-flight work first; reproduce only if safe to repeat and still authorized. Preserve command, exit code, error class and minimum relevant context; do not infer root cause from one failure.
2. Classify it as implementation defect, test/data error, environment difference, execution-context isolation, network, authority or credential issue, tool capability gap, missing real evidence, or missing user decision.
3. Diagnose without changing state first. Read machine, project, runtime, and client facts; confirm which account, credential store, network, service, or tool is actually in use.
4. Within existing authority, choose the smallest recovery: fix implementation, rerun the reliable command, use an equivalent authorized execution context, use an installed alternative client, or roll back a reversible project-level change.
5. After recovery, verify the original failure condition; rerun the action only if safe to repeat and covered by authority, with verification proportionate to this change's risk. For unknown, limited-use or unsafe-to-repeat actions, reconcile the original operation's receipt under [authority continuity and recovery](context-lifecycle.md#recovery); do not automatically replay it or refund capacity. Return to the original node only after its gate passes.

## Execution-context isolation

Sandbox, desktop session, CI, container, CLI, connector, and browser may have different network, filesystem, credential stores, and login state. A 401, missing credential, or inaccessible resource in one context does not independently prove the account, token, or service is invalid.

When a failure concerns authentication, network, or tool visibility:

1. Record the failed context and exact error.
2. Without browser login state, software installation, or persistent configuration changes, inspect an equivalent authorized context.
3. Compare account, authority, target resource, and command result.
4. Declare a real authentication, authority, or service block only after every allowed context fails.

Do not hand a safely diagnosable or recoverable problem to the user early. Do not bypass failure through silent login, installation, broader authority, paid service, destructive action, or speculative change.

## Stop conditions

Pause and report only when:

- outcome, scope, architecture, or acceptance needs a material decision;
- recovery needs new login, credential, authority, persistent configuration, paid service, browser session, or external coordination;
- recovery is irreversible for files, data, history, infrastructure, or production;
- required real sample, account, device, service, or acceptance evidence does not exist; or
- all safe recovery paths inside current authority are exhausted.

The report states attempted actions, evidence, confirmed root cause, excluded paths, the only remaining block, and the exact unblock condition. Do not ask the user to repeat checks already completed by the agent.

<a id="stall-recovery"></a>
## Sub-Session Timeout Probe and Automatic Recovery

When a background command, remote connection, or external probe may hang with no output or block on an interactive prompt, follow "preventive bounds -> read-only timeout-probe sub-session -> side-effect-safe main-session recovery" rather than waiting indefinitely or replaying unsafe side effects.

1. **Set preventive bounds before launching**: Attach non-interactive flags, explicit connect timeouts, and total runtime limits to every potentially blocking remote/network/background command, and pass a host timeout notification when supported. Classify its side-effect class (`readonly`, `idempotent`, or default `non-idempotent`) and whether host elevation/approval (`elevated`) applies.
2. **Authorize and launch a read-only timeout-probe sub-session**: When running a long or hang-prone task and delegation is either user-approved or pre-authorized by the project overlay's `WATCHDOG` policy, launch a strictly **read-only** timeout-probe sub-session before idling:
   - **Read-only boundary**: The probe sub-session never edits files, modifies state/evidence, terminates tasks, replays commands, or expands authority. It uses a single host one-shot timer (never a busy-wait `sleep` loop) and runs the read-only classifier [stall_probe.py](../stall_probe.py) (`python -B -X utf8 <skill>/references/stall_probe.py --log <log> --started-at <ts> --side-effect <class> [--elevated] [--evidence-sufficient] --json`).
   - **Redacted wakeup**: The probe returns only a structured verdict (`state`, `recommended_action`, `approval_prompt_suspected`, elapsed/silent seconds, and `[REDACTED]` log tail) to wake the idle main session automatically. When existing verified evidence already answers the step, pass `--evidence-sufficient` so the main session terminates the redundant task and reuses prior evidence.
3. **Fallback when sub-sessions or delegation authority are absent**: Never fabricate a subagent. Use the host's native timeout notification or a same-session one-shot timer to wake up and run the same `stall_probe.py --json` classifier directly, noting the fallback in the receipt.
4. **Side-effect-safe automatic recovery by the main session (single writer)**: Upon wakeup, confirm whether the task already exited; if still stuck, terminate it as the sole state writer and execute the action matching `attempts <= max_attempts` (default max `2` bounded attempts):

| Classified state / class | Recovery action (`recommended_action`) | Guardrail and limit |
|---|---|---|
| `completed_in_log` | `collect_result_and_continue` | Read the full output/result and continue without killing completed work |
| `superseded_by_existing_evidence` | `terminate_and_reuse_existing_evidence` | Terminate the redundant task and reuse already verified evidence |
| `approval_prompt_suspected` (`elevated` + empty/boilerplate log) | `check_pending_approval_or_escalate` | Never retry in a loop; inspect whether a host approval dialog is waiting and escalate with a [visible stop reason](gates.md#stop-reason) |
| `readonly` | `terminate_and_retry_bounded` | Terminate the hung task, tighten non-interactive and timeout flags, and run at most 1 bounded retry (total `<= 2` attempts) |
| `idempotent` | `terminate_reconcile_then_retry_bounded` | Perform a read-only target check first; retry once with explicit timeouts only if the idempotent state is absent |
| `non-idempotent` (fail-safe default) | `terminate_and_reconcile_readonly` | **Never replay blindly**; reconcile read-only under [authority continuity and recovery](context-lifecycle.md#recovery), or record unknown outcome in `.delivery/state.md` and pause |
| Attempt limit reached (`attempts >= max_attempts`) | `terminate_and_escalate_to_user` | Stop retrying; report redacted diagnostics, excluded paths, and unblock conditions using a [visible stop reason](gates.md#stop-reason) |
