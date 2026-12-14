#!/usr/bin/env python3
"""Delivery Harness stall probe: read-only log & timeout classifier.

A single-file, standard-library tool for Python 3.9+. Used by a read-only
timeout-probe sub-session (or the main session when sub-sessions are
unavailable) to diagnose potentially hung background or remote commands
without modifying workspace state, replaying side effects, or exposing secrets.

Exit codes: 0 = active/completed (healthy), 1 = stall/timeout/superseded
(needs recovery), 2 = usage or argument error.
"""

from __future__ import annotations

import argparse
import datetime
import json
import math
import re
import sys
import time
from pathlib import Path

EXIT_HEALTHY = 0
EXIT_NEEDS_RECOVERY = 1
EXIT_ERROR = 2

SCHEMA = 1
TOOL = "delivery-harness-stall-probe"

DEFAULT_SILENT_SECONDS = 60.0
DEFAULT_MAX_SECONDS = 300.0
DEFAULT_MAX_ATTEMPTS = 2
DEFAULT_TAIL_LINES = 20
MAX_TAIL_CHARS = 4000

ANSI_RE = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)")
BOILERPLATE_RES = (
    re.compile(r"InitializeDefaultDrives", re.I),
)
INTERACTIVE_PROMPT_RES = (
    re.compile(r"password:", re.I),
    re.compile(r"(?:enter\s+[^\r\n]*passphrase|passphrase\s*:)", re.I),
    re.compile(r"are you sure you want to continue connecting", re.I),
    re.compile(r"\(yes/no", re.I),
    re.compile(r"\[y/n\]", re.I),
    re.compile(r"press any key", re.I),
    re.compile(r"enter (?:otp|2fa|verification) code", re.I),
    re.compile(r"confirm\s*\[y/n\]", re.I),
)

SECRET_RULES = (
    (re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----[\s\S]*?(?:-----END [A-Z0-9 ]*PRIVATE KEY-----|$)"), "[REDACTED]"),
    (re.compile(r"(?i)(Bearer\s+)([A-Za-z0-9._\-~+/=]{8,})"), r"\1[REDACTED]"),
    (re.compile(r"(?i)(Basic\s+)([A-Za-z0-9+/=]{8,})"), r"\1[REDACTED]"),
    (re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9_]{16,}|github_pat_[A-Za-z0-9_]{20,})\b"), "[REDACTED]"),
    (re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b"), "[REDACTED]"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "[REDACTED]"),
    (re.compile(r"\bsk-[A-Za-z0-9_-]{16,}\b"), "[REDACTED]"),
    (re.compile(r"(?<=://)[^/\s:@]+:[^/\s@]+(?=@)"), "[REDACTED]"),
    (re.compile(r"""(?i)(["']?\b(?:password|passwd|secret|token|api[_-]?key)\b["']?\s*[:=]\s*["'])([^"'\r\n]+)(["'])"""), r"\1[REDACTED]\3"),
    (re.compile(r"""(?i)(["']?\b(?:password|passwd|secret|token|api[_-]?key)\b["']?\s*[:=]\s*)([^\s'",;}\]`]+)"""), r"\1[REDACTED]"),
)


def read_skill_version() -> str:
    """Return the Skill Version declared in SKILL.md."""
    skill_md = Path(__file__).resolve().parents[1] / "SKILL.md"
    if not skill_md.is_file():
        return "unknown"
    for line in skill_md.read_text(encoding="utf-8").splitlines():
        if line.startswith("Version:"):
            return line.split(":", 1)[1].strip().strip("`")
    return "unknown"


def _parse_ts(value: str) -> float:
    text = value.strip()
    if not text:
        raise ValueError("empty timestamp")
    try:
        ts = float(text)
    except ValueError:
        if text.endswith(("Z", "z")):
            text = text[:-1] + "+00:00"
        ts = datetime.datetime.fromisoformat(text).timestamp()
    if not math.isfinite(ts):
        raise ValueError("non-finite timestamp")
    return ts


def redact_text(text: str) -> tuple[str, int]:
    """Mask secret-like values in diagnostic excerpts without echoing raw values."""
    redactions = 0
    out = text
    for pattern, repl in SECRET_RULES:
        out, count = pattern.subn(repl, out)
        redactions += count
    return out, redactions


def _extract_meaningful_lines(raw_text: str) -> list[str]:
    clean = ANSI_RE.sub("", raw_text)
    lines: list[str] = []
    for raw_line in clean.splitlines():
        line = raw_line.rstrip("\r").strip()
        if not line:
            continue
        if any(pat.search(line) for pat in BOILERPLATE_RES):
            continue
        lines.append(line)
    return lines


def _select_recovery_action(side_effect: str, attempts: int, max_attempts: int) -> str:
    if attempts >= max_attempts:
        return "terminate_and_escalate_to_user"
    if side_effect == "readonly":
        return "terminate_and_retry_bounded"
    if side_effect == "idempotent":
        return "terminate_reconcile_then_retry_bounded"
    return "terminate_and_reconcile_readonly"


def _build_next_steps(state: str, action: str, approval_suspected: bool) -> list[str]:
    if state == "completed_in_log":
        return ["Read the full task output or target state and proceed to the next node."]
    if state == "running_active":
        return ["Keep waiting or schedule a follow-up one-shot probe after the remaining timeout window."]
    if action == "terminate_and_reuse_existing_evidence":
        return ["Terminate the redundant background task and reuse the already confirmed evidence."]
    if approval_suspected or action == "check_pending_approval_or_escalate":
        return [
            "Check whether the host UI has a pending elevated/unsandboxed approval prompt.",
            "Do not auto-retry in a loop; ask the user to confirm or cancel the stalled task.",
        ]
    if action == "terminate_and_retry_bounded":
        return [
            "Terminate the stalled task and verify any non-interactive and connect/total timeout flags.",
            "Run one bounded retry with tightened timeouts inside the attempt budget.",
        ]
    if action == "terminate_reconcile_then_retry_bounded":
        return [
            "Terminate the stalled task and run a read-only target check to see if the idempotent state was already reached.",
            "Retry at most once with explicit timeouts only if the target state is not yet present.",
        ]
    if action == "terminate_and_reconcile_readonly":
        return [
            "Terminate the stalled task; do NOT replay the non-idempotent operation blindly.",
            "Perform read-only reconciliation or record the unknown outcome in sole state and wait for user decision.",
        ]
    return [
        "Terminate the stalled task; bounded recovery attempts are exhausted.",
        "Report observed diagnostics, excluded paths, and unblock conditions to the user.",
    ]


def analyze_stall(
    *,
    log_path: Path | None,
    task_id: str | None,
    started_ts: float | None,
    now_ts: float,
    silent_seconds: float,
    max_seconds: float,
    side_effect: str,
    elevated: bool,
    done_regex: re.Pattern[str] | None,
    evidence_sufficient: bool,
    attempts: int,
    max_attempts: int,
    tail_lines: int,
) -> dict:
    if log_path is not None and log_path.exists() and not log_path.is_file():
        raise OSError(f"log path is not a regular file: {log_path}")
    log_exists = bool(log_path is not None and log_path.is_file())
    raw_bytes = 0
    meaningful_lines_list: list[str] = []
    log_mtime = now_ts
    log_ctime = now_ts

    if log_exists and log_path is not None:
        stat = log_path.stat()
        log_mtime = stat.st_mtime
        log_ctime = getattr(stat, "st_birthtime", stat.st_ctime)
        data = log_path.read_bytes()
        raw_bytes = len(data)
        decoded = data.decode("utf-8", errors="replace")
        meaningful_lines_list = _extract_meaningful_lines(decoded)

    effective_started = started_ts if started_ts is not None else (log_ctime if log_exists else now_ts)
    elapsed_seconds = max(0.0, now_ts - effective_started)
    meaningful_text = "\n".join(meaningful_lines_list)
    meaningful_bytes = len(meaningful_text.encode("utf-8")) if meaningful_lines_list else 0

    if log_exists and meaningful_bytes > 0:
        silent_observed = max(0.0, now_ts - log_mtime)
    else:
        silent_observed = elapsed_seconds

    tail_source = "\n".join(meaningful_lines_list[-tail_lines:]) if tail_lines > 0 and meaningful_lines_list else ""
    tail_excerpt, redactions_count = redact_text(tail_source)
    if len(tail_excerpt) > MAX_TAIL_CHARS:
        tail_excerpt = "...[truncated]\n" + tail_excerpt[-MAX_TAIL_CHARS:]

    done_matched = bool(done_regex is not None and meaningful_text and done_regex.search(meaningful_text))
    prompt_check_lines = meaningful_lines_list[-3:]
    prompt_matched = (
        silent_observed >= min(3.0, silent_seconds)
        and any(
            pat.search(line)
            for line in prompt_check_lines
            for pat in INTERACTIVE_PROMPT_RES
        )
    )

    approval_prompt_suspected = False
    if evidence_sufficient:
        state = "superseded_by_existing_evidence"
        needs_recovery = True
        recommended_action = "terminate_and_reuse_existing_evidence"
        reason = "existing verified evidence already answers this check; waiting task is redundant"
    elif done_matched:
        state = "completed_in_log"
        needs_recovery = False
        recommended_action = "collect_result_and_continue"
        reason = "done-pattern matched meaningful log output"
    elif prompt_matched:
        state = "stalled_interactive_prompt"
        needs_recovery = True
        recommended_action = _select_recovery_action(side_effect, attempts, max_attempts)
        reason = "interactive credential or confirmation prompt detected in log tail"
    elif elapsed_seconds >= max_seconds:
        state = "timed_out_hard"
        needs_recovery = True
        if elevated and meaningful_bytes == 0:
            approval_prompt_suspected = True
            recommended_action = "check_pending_approval_or_escalate"
            reason = f"elapsed {elapsed_seconds:.1f}s >= max {max_seconds:.1f}s with empty elevated log; pending approval dialog suspected"
        else:
            recommended_action = _select_recovery_action(side_effect, attempts, max_attempts)
            reason = f"elapsed {elapsed_seconds:.1f}s >= hard timeout {max_seconds:.1f}s"
    elif meaningful_bytes == 0 and elapsed_seconds >= silent_seconds:
        state = "stalled_empty_log"
        needs_recovery = True
        if elevated:
            approval_prompt_suspected = True
            recommended_action = "check_pending_approval_or_escalate"
            reason = f"no meaningful log output after {elapsed_seconds:.1f}s (>= {silent_seconds:.1f}s) on elevated command"
        else:
            recommended_action = _select_recovery_action(side_effect, attempts, max_attempts)
            reason = f"no meaningful log output after {elapsed_seconds:.1f}s (>= {silent_seconds:.1f}s)"
    elif meaningful_bytes > 0 and silent_observed >= silent_seconds:
        state = "stalled_silent_tail"
        needs_recovery = True
        recommended_action = _select_recovery_action(side_effect, attempts, max_attempts)
        reason = f"log tail unchanged for {silent_observed:.1f}s (>= {silent_seconds:.1f}s)"
    else:
        state = "running_active"
        needs_recovery = False
        recommended_action = "continue_wait"
        reason = f"task within active window (elapsed {elapsed_seconds:.1f}s, silent {silent_observed:.1f}s)"

    return {
        "schema": SCHEMA,
        "tool": TOOL,
        "tool_version": read_skill_version(),
        "task_id": task_id,
        "state": state,
        "needs_recovery": needs_recovery,
        "recommended_action": recommended_action,
        "approval_prompt_suspected": approval_prompt_suspected,
        "reason": reason,
        "side_effect": side_effect,
        "attempts": attempts,
        "max_attempts": max_attempts,
        "elapsed_seconds": round(elapsed_seconds, 1),
        "silent_seconds_observed": round(silent_observed, 1),
        "thresholds": {
            "silent_seconds": silent_seconds,
            "max_seconds": max_seconds,
        },
        "log": {
            "path": str(log_path) if log_path is not None else None,
            "exists": log_exists,
            "raw_bytes": raw_bytes,
            "meaningful_bytes": meaningful_bytes,
            "meaningful_lines": len(meaningful_lines_list),
            "redactions_count": redactions_count,
            "tail_excerpt": tail_excerpt,
        },
        "next_steps": _build_next_steps(state, recommended_action, approval_prompt_suspected),
    }


def _parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Read-only timeout/stall probe for Delivery Harness tasks.")
    parser.add_argument("--log", help="Path to the background task log file")
    parser.add_argument("--task-id", help="Opaque background task identifier")
    parser.add_argument("--started-at", help="Task start timestamp (ISO-8601 or Unix epoch seconds)")
    parser.add_argument("--now", help="Override current timestamp (ISO-8601 or Unix epoch seconds)")
    parser.add_argument("--silent-seconds", type=float, default=DEFAULT_SILENT_SECONDS,
                        help=f"Silence threshold before declaring a stall (default {DEFAULT_SILENT_SECONDS})")
    parser.add_argument("--max-seconds", type=float, default=DEFAULT_MAX_SECONDS,
                        help=f"Hard runtime ceiling in seconds (default {DEFAULT_MAX_SECONDS})")
    parser.add_argument("--side-effect", choices=("readonly", "idempotent", "non-idempotent"),
                        default="non-idempotent", help="Side-effect class of the monitored command")
    parser.add_argument("--elevated", action="store_true",
                        help="Mark command as elevated/unsandboxed (may stall on host approval)")
    parser.add_argument("--done-pattern", help="Regex pattern proving completion in meaningful log output")
    parser.add_argument("--evidence-sufficient", action="store_true",
                        help="Mark prior verified observations as already sufficient")
    parser.add_argument("--attempts", type=int, default=1, help="Current attempt count (default 1)")
    parser.add_argument("--max-attempts", type=int, default=DEFAULT_MAX_ATTEMPTS,
                        help=f"Maximum bounded attempts allowed (default {DEFAULT_MAX_ATTEMPTS})")
    parser.add_argument("--tail-lines", type=int, default=DEFAULT_TAIL_LINES,
                        help=f"Meaningful tail lines to include (default {DEFAULT_TAIL_LINES})")
    parser.add_argument("--json", action="store_true", help="Emit JSON result")
    parser.add_argument("--version", action="store_true", help="Print Skill version and exit")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    try:
        args = _parse_args(sys.argv[1:] if argv is None else argv)
    except SystemExit as exc:
        return EXIT_ERROR if exc.code != 0 else EXIT_HEALTHY

    if args.version:
        print(read_skill_version())
        return EXIT_HEALTHY

    if (
        not math.isfinite(args.silent_seconds)
        or not math.isfinite(args.max_seconds)
        or args.silent_seconds <= 0
        or args.max_seconds <= 0
        or args.attempts < 1
        or args.max_attempts < 1
        or args.tail_lines < 0
    ):
        print("Invalid numeric argument: thresholds must be finite > 0, attempts >= 1, tail-lines >= 0.", file=sys.stderr)
        return EXIT_ERROR

    try:
        now_ts = _parse_ts(args.now) if args.now else time.time()
        started_ts = _parse_ts(args.started_at) if args.started_at else None
    except (ValueError, OSError, OverflowError) as exc:
        print(f"Invalid timestamp: {exc}", file=sys.stderr)
        return EXIT_ERROR

    done_regex = None
    if args.done_pattern:
        try:
            done_regex = re.compile(args.done_pattern, re.M)
        except re.error as exc:
            print(f"Invalid --done-pattern regex: {exc}", file=sys.stderr)
            return EXIT_ERROR

    log_path = Path(args.log) if args.log else None
    try:
        result = analyze_stall(
            log_path=log_path,
            task_id=args.task_id,
            started_ts=started_ts,
            now_ts=now_ts,
            silent_seconds=args.silent_seconds,
            max_seconds=args.max_seconds,
            side_effect=args.side_effect,
            elevated=args.elevated,
            done_regex=done_regex,
            evidence_sufficient=args.evidence_sufficient,
            attempts=args.attempts,
            max_attempts=args.max_attempts,
            tail_lines=args.tail_lines,
        )
    except OSError as exc:
        print(f"Failed to read log file: {exc}", file=sys.stderr)
        return EXIT_ERROR

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(
            f"[{result['state']}] action={result['recommended_action']} "
            f"elapsed={result['elapsed_seconds']}s silent={result['silent_seconds_observed']}s "
            f"- {result['reason']}"
        )

    return EXIT_NEEDS_RECOVERY if result["needs_recovery"] else EXIT_HEALTHY


if __name__ == "__main__":
    sys.exit(main())
