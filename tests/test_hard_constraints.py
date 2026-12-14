"""Demo repository for hard constraints, compaction recovery and formatting.

Each test builds a throwaway Git repository, shows a check failing on the
anti-pattern, applies the fix and shows the same check passing:

  state lint (j), daily evidence count (l), review round cap (m), formatting
  flow (format_flow.py markers/tree + line-length guard template), plus the
  other hard-constraint checks (k, n, o) and the skill's own rule table.

Run: python -m unittest discover -s tests -v
Compaction cases rehearse the documented protocol, not an automatic compactor.
Needs git; the formatting test also needs node and `npx prettier@3.3.3` (skipped otherwise).
"""

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PREFLIGHT = ROOT / "references" / "preflight.py"
FORMAT_FLOW = ROOT / "references" / "format_flow.py"
STALL_PROBE = ROOT / "references" / "stall_probe.py"
GUARD = ROOT / "assets" / "line-length-guard.test.template.mjs"
PRETTIER = "prettier@3.3.3"

sys.path.insert(0, str(PREFLIGHT.parent))
import preflight
sys.path.pop(0)

GOOD_STATE = """# Harness 状态

## 三句话

- 现在在：登录页修复已经实现，正在等第一轮复审的结论。
- 下一步：根据复审结论决定是否合并到主线。
- 在等：负责人对第一轮复审的结论。

## 范围与活动节点

- 目标与边界：示例仓库的主线，只包含登录页。
- 活动节点：登录页修复；状态：等证据。

## 授权与作用域

- 来源：负责人 2026-10-25 的会话指令；获准动作：本地提交；范围：登录页；适用：登录页修复这一个任务。
- 不在该授权内：推送、发布和任何新任务。

## 证据与未知结果

{evidence}
## 复审轮次

- 登录页修复：第 {round} 轮；点名：{named}。

## 恢复入口

- 恢复入口：本文件与提交历史。
"""

BAD_STATE = """# 状态

## 当前

- N2 done → 等 R1
- 授权：push ok
"""


def evidence_lines(count, date="2026-10-25"):
    return "".join(
        f"- E{n} [门结论] {date} 第 {n} 项门检查通过；[回执](artifacts/r.md)。\n" for n in range(1, count + 1)
    )


class Repo:
    def __init__(self, base: Path):
        self.path = base / "demo"
        self.path.mkdir()
        self.git("init", "-q", "-b", "main")
        for key, value in (("user.name", "Example Author"), ("user.email", "author@example.invalid"),
                           ("commit.gpgsign", "false"), ("core.autocrlf", "false")):
            self.git("config", key, value)
        self.write(".delivery/artifacts/r.md", "receipt\n")

    def git(self, *args, check=True):
        proc = subprocess.run(["git", *args], cwd=self.path, capture_output=True, text=True, encoding="utf-8")
        if check and proc.returncode != 0:
            raise AssertionError(f"git {args} failed: {proc.stderr}")
        return proc.stdout.strip()

    def write(self, relative, text):
        path = self.path / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")

    def config(self, **overrides):
        data = {"schema": 1, "record": {"path": ".delivery/state.md"}}
        data.update(overrides)
        self.write(".delivery/preflight.json", json.dumps(data, ensure_ascii=False))

    def state(self, evidence="", round_=1, named="无"):
        self.write(".delivery/state.md", GOOD_STATE.format(evidence=evidence, round=round_, named=named))

    def commit(self, message="change"):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)
        return self.git("rev-parse", "HEAD")

    def preflight(self, *args):
        proc = subprocess.run([sys.executable, "-B", "-X", "utf8", str(PREFLIGHT), "--root", str(self.path), *args, "--json"],
                              capture_output=True, text=True, encoding="utf-8")
        payload = json.loads(proc.stdout)
        return proc.returncode, {item["id"]: item for item in payload["checks"]}

    def run(self, *cmd, env=None):
        return subprocess.run(list(cmd), cwd=self.path, capture_output=True, text=True, encoding="utf-8",
                              env=dict(os.environ, **(env or {})))


def kinds(check):
    return {item["type"] for item in check["findings"]}


@unittest.skipUnless(shutil.which("git"), "git is required")
class HardConstraintDemo(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Repo(Path(self.tmp.name))
        self.repo.config()

    def tearDown(self):
        self.tmp.cleanup()

    def test_state_lint_fails_on_shorthand_then_passes(self):
        self.repo.write(".delivery/state.md", BAD_STATE)
        self.repo.commit("bad state")
        code, checks = self.repo.preflight()
        self.assertEqual(code, 1)
        self.assertEqual(checks["j"]["status"], "fail")
        self.assertTrue({"state-three-sentences-missing", "state-shorthand", "state-id-without-meaning",
                         "state-incomplete-sentence", "state-authorization-missing"} <= kinds(checks["j"]))
        self.assertEqual(checks["m"]["status"], "fail")
        self.repo.state()
        self.repo.commit("good state")
        code, checks = self.repo.preflight()
        self.assertEqual((checks["j"]["status"], checks["m"]["status"]), ("pass", "pass"), checks["j"]["findings"])
        self.assertEqual(code, 0)

    def test_state_over_eighty_lines_fails(self):
        self.repo.state(evidence="".join(f"补充说明第 {n} 句。\n" for n in range(60)))
        _, checks = self.repo.preflight()
        self.assertEqual(checks["e"]["status"], "fail")

    def test_daily_evidence_count_prompts_then_passes(self):
        self.repo.state()
        self.repo.commit("baseline")
        self.repo.state(evidence=evidence_lines(6))
        code, checks = self.repo.preflight()
        self.assertEqual((code, checks["l"]["status"]), (0, "warn"))  # default: a prompt, not a block
        self.repo.config(checks={"l": "block"})
        code, checks = self.repo.preflight()
        self.assertEqual((code, checks["l"]["status"]), (1, "fail"))
        self.assertEqual(kinds(checks["n"]), {"severity-change-without-decision"})  # changing a severity needs a decision
        self.repo.write(".delivery/decisions.md", "## D1（每日计数改为阻断）\n\n- 类型：规则。\n"
                        "- 规则：checks.l 设为 block，超过每日阈值即阻断提交。\n- 补充或取代：补充 H1。\n"
                        "- 依据：示例复盘。\n- 检查：preflight 检查 l。\n- 违反：0 次。\n")
        _, checks = self.repo.preflight()
        self.assertEqual(checks["n"]["status"], "pass", checks["n"]["findings"])
        self.repo.state(evidence=evidence_lines(5))
        code, checks = self.repo.preflight()
        self.assertEqual((code, checks["l"]["status"], checks["k"]["status"]), (0, "pass", "pass"))

    def test_evidence_kind_and_minor_batch(self):
        self.repo.write("web/style.css", "a { color: red; }\n")
        self.repo.state()
        self.repo.commit("baseline")
        self.repo.write("web/style.css", "a { color: blue; }\n")
        self.repo.state(evidence="- E1 2026-10-25 按钮颜色调整；[回执](artifacts/r.md)。\n")
        _, checks = self.repo.preflight()
        self.assertTrue({"evidence-kind-missing", "minor-batch-evidence"} <= kinds(checks["k"]))
        self.repo.state()
        code, checks = self.repo.preflight()
        self.assertEqual((code, checks["k"]["status"]), (0, "pass"))

    def test_third_review_round_blocks_until_owner_names_it(self):
        self.repo.state(round_=3)
        code, checks = self.repo.preflight()
        self.assertEqual((code, checks["m"]["status"]), (1, "fail"))
        self.assertIn("stop here", checks["m"]["findings"][0]["message"])
        self.repo.state(round_=3, named="负责人张三，2026-10-25 会话指令")
        code, checks = self.repo.preflight()
        self.assertEqual((code, checks["m"]["status"]), (0, "pass"))

    def test_decision_register_rejects_vague_or_unchecked_rules(self):
        self.repo.state()
        entry = ("## D1（复审上限）\n\n- 类型：硬约束。\n- 规则：{rule}\n- 补充或取代：新规则。\n"
                 "- 依据：示例审阅报告。\n- 检查：{check}\n- 违反：2 次。\n")
        self.repo.write(".delivery/decisions.md", entry.format(rule="必要时限制复审轮次。", check="无。"))
        code, checks = self.repo.preflight()
        self.assertEqual(code, 1)
        self.assertTrue({"decision-vague-word", "decision-check-missing", "decision-escalation-required"}
                        <= kinds(checks["n"]))
        self.repo.write(".delivery/decisions.md",
                        entry.format(rule="同一改动的独立复审超过 2 轮时停止。", check="preflight 检查 m。"))
        self.repo.write("AGENTS.md", "- 复审上限见 D1（复审上限），由 preflight 检查。\n- 另见 D9。\n")
        _, checks = self.repo.preflight()
        self.assertEqual(kinds(checks["n"]), {"executor-unknown-decision"})
        self.repo.write("AGENTS.md", "- 复审上限见 D1（复审上限），由 preflight 检查。\n")
        code, checks = self.repo.preflight()
        self.assertEqual((code, checks["n"]["status"]), (0, "pass"))

    def test_new_branch_fails_detached_worktree_passes(self):
        self.repo.state()
        self.repo.commit("baseline")
        self.repo.git("branch", "feature")
        code, checks = self.repo.preflight()
        self.assertEqual((code, checks["o"]["status"]), (1, "fail"))
        self.repo.git("branch", "-D", "feature")
        worktree = Path(self.tmp.name) / "parallel"
        self.repo.git("worktree", "add", "--detach", str(worktree), "main")
        (worktree / "notes.txt").write_text("parallel task\n", encoding="utf-8")
        subprocess.run(["git", "add", "-A"], cwd=worktree, check=True)
        subprocess.run(["git", "commit", "-q", "-m", "parallel task"], cwd=worktree, check=True)
        sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=worktree, capture_output=True, text=True).stdout.strip()
        self.repo.git("merge", "--ff-only", sha)
        self.repo.git("worktree", "remove", str(worktree))
        code, checks = self.repo.preflight()
        self.assertEqual((code, checks["o"]["status"]), (0, "pass"))
        self.assertEqual(self.repo.git("rev-parse", "main"), sha)

    def test_raw_templates_fail_only_on_unfilled_placeholders(self):
        for language in ("", "en"):
            with self.subTest(language=language or "zh"):
                self.repo.write(".delivery/state.md",
                                (ROOT / "assets" / language / "harness-state.template.md").read_text(encoding="utf-8"))
                _, checks = self.repo.preflight()
                self.assertTrue(kinds(checks["j"]) <= {"state-three-sentences-empty", "state-not-covered-missing"},
                                checks["j"]["findings"])
                self.assertEqual(checks["m"]["status"], "pass")


def prettier_available():
    if not (shutil.which("node") and shutil.which("npx")):
        return False
    try:
        return subprocess.run(["npx", "--yes", PRETTIER, "--version"], capture_output=True, timeout=180).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


LONG_SOURCE = "export const table = {" + ",".join(f"k{n}:{n}" for n in range(60)) + "};\n" \
              'export const label = "' + "x" * 200 + '";\n'
SOURCE_TEST = """import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
test('table keeps its first keys', () => {
  const src = readFileSync('src/app.js', 'utf8');
  assert.ok(src.includes('k0:0,k1:1'));
});
"""


@unittest.skipUnless(shutil.which("git"), "git is required")
class FormattingFlowDemo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not prettier_available():
            raise unittest.SkipTest(f"node/npx with {PRETTIER} unavailable (environment, not a regression)")

    def flow(self, repo, *args):
        return repo.run(sys.executable, "-B", "-X", "utf8", str(FORMAT_FLOW), "--root", str(repo.path), *args)

    def test_format_markers_guard_and_tree_replay(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Repo(Path(tmp))
            repo.write("src/app.js", LONG_SOURCE)
            repo.write("test/app.test.mjs", SOURCE_TEST)
            repo.write("test/guard.test.mjs", GUARD.read_text(encoding="utf-8"))
            pre = repo.commit("before formatting")
            guard_env = {"GUARD_ROOTS": "src", "GUARD_MAX": "100"}
            self.assertNotEqual(repo.run("node", "--test", "test/guard.test.mjs", env=guard_env).returncode, 0,
                                "the guard must fail on the pre-format code")

            style = self.flow(repo, "style")
            self.assertEqual(style.returncode, 0, style.stderr)
            config = json.loads(style.stdout)
            self.assertEqual(config["embeddedLanguageFormatting"], "off")
            repo.write(".prettierrc.json", style.stdout)
            self.assertEqual(repo.run("npx", "--yes", PRETTIER, "--write", "src").returncode, 0)
            formatted = repo.commit("style: mechanical formatting only")

            lost = self.flow(repo, "markers", "--old", pre)
            self.assertEqual(lost.returncode, 1, lost.stdout)
            self.assertIn("LOST test/app.test.mjs:6", lost.stdout)
            repo.write("test/app.test.mjs", SOURCE_TEST.replace("src.includes('k0:0,k1:1')",
                                                                "/k0:\\s*0,\\s*k1:\\s*1/.test(src)"))
            repo.commit("test: read formatted source")
            fixed = self.flow(repo, "markers", "--old", pre)
            self.assertEqual(fixed.returncode, 0, fixed.stdout)
            self.assertEqual(repo.run("node", "--test", "test/guard.test.mjs", env=guard_env).returncode, 0)
            self.assertEqual(repo.run("node", "--test", "test/app.test.mjs").returncode, 0)

            # Target machine: replay the formatting on the old commit in a detached worktree, compare trees.
            replay = Path(tmp) / "replay"
            repo.git("worktree", "add", "--detach", str(replay), pre)
            (replay / ".prettierrc.json").write_text(style.stdout, encoding="utf-8")
            subprocess.run(["npx", "--yes", PRETTIER, "--write", "src"], cwd=replay, capture_output=True, check=True)
            expected = repo.git("rev-parse", f"{formatted}^{{tree}}")
            same = subprocess.run([sys.executable, str(FORMAT_FLOW), "--root", str(replay), "tree", "--ref", "WORKTREE",
                                   "--expect", expected], capture_output=True, text=True)
            self.assertEqual(same.returncode, 0, same.stdout + same.stderr)
            (replay / "src" / "app.js").write_text("drift\n", encoding="utf-8")
            drift = subprocess.run([sys.executable, str(FORMAT_FLOW), "--root", str(replay), "tree", "--ref", "WORKTREE",
                                    "--expect", expected], capture_output=True, text=True)
            self.assertEqual(drift.returncode, 1)
            repo.git("worktree", "remove", "--force", str(replay))


class SkillRuleTable(unittest.TestCase):
    """H5 applied to the skill itself: every hard constraint names an existing mechanical check."""

    def test_every_hard_constraint_has_a_check(self):
        sys.path.insert(0, str(PREFLIGHT.parent))
        try:
            import preflight  # noqa: E402
        finally:
            sys.path.pop(0)
        for language in ("", "en"):
            text = (ROOT / "references" / language / "hard-constraints.md").read_text(encoding="utf-8")
            rows = re.findall(r"(?m)^\| \[?(H\d)\]?.*\|\s*`?([a-o](?:[, ]+[a-o])*)`?\s*\|\s*$", text)
            with self.subTest(language=language or "zh"):
                self.assertEqual([h for h, _ in rows], [f"H{n}" for n in range(1, 7)], "rule table rows")
                for _, checks in rows:
                    for check in re.findall(r"[a-o]", checks):
                        self.assertIn(check, preflight.CHECK_TITLES)


class CompactionBudget(unittest.TestCase):
    def test_utf8_bytes_and_crlf_soft_budget_at_existing_pointer(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            state = root / "governance/current.md"
            state.parent.mkdir()
            cfg = preflight.default_config()
            cfg["record"]["path"] = "governance/current.md"
            # 5120 bytes including CRLF: character counts would miss the limit.
            data = ("字" * 1706).encode() + b"\r\n"
            state.write_bytes(data)
            self.assertEqual(preflight.check_limits(root, cfg)["status"], "pass")
            state.write_bytes(data + b"x")
            result = preflight.check_limits(root, cfg)
            self.assertEqual(result["status"], "warn")
            self.assertEqual(result["findings"][0]["type"], "record-soft-byte-budget")
            self.assertIn("5121 bytes", result["note"])
            self.assertEqual(state.read_bytes(), data + b"x", "checks must never truncate")
            cfg["limits"]["record_soft_max_bytes"] = 0
            self.assertEqual(preflight.check_limits(root, cfg)["status"], "pass")

    def test_soft_bytes_do_not_hide_the_existing_line_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".delivery").mkdir()
            (root / ".delivery/state.md").write_bytes((b"x" * 100 + b"\r\n") * 81)
            result = preflight.check_limits(root, preflight.default_config())
            self.assertEqual(result["status"], "fail")
            self.assertEqual({f["type"] for f in result["findings"]},
                             {"record-too-long", "record-soft-byte-budget"})


class CompactionContract(unittest.TestCase):
    def test_both_languages_route_updates_and_define_recovery_checks(self):
        required = {
            "": ("每次状态更新前", "5120", "原字节", "Git", "来源哈希", "最后", "不返还", "零差异"),
            "en/": ("Before every state update", "5120", "original bytes", "Git", "source hash",
                    "last", "does not return", "zero diff"),
        }
        for language, terms in required.items():
            base = ROOT / "references" / language
            with self.subTest(language=language):
                self.assertIn("context-lifecycle.md#triggers", (base / "core.md").read_text(encoding="utf-8"))
                lifecycle = (base / "context-lifecycle.md").read_text(encoding="utf-8")
                for term in terms:
                    self.assertIn(term, lifecycle)
                self.assertIn("[preflight](preflight.md)", lifecycle)
                self.assertIn("`record.path`", lifecycle)

    def test_long_history_unknown_restore_drift_interruption_and_noop_rehearsal(self):
        """Execute procedure/recovery steps on disposable, explicitly synthetic data."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            state, process = root / "current.md", root / "index.md"
            receipt = root / "receipt.md"
            receipt.write_bytes(b"synthetic receipt\n")
            essentials = (b"scope=local; approval=owner receipt; used=0; reserved=1; remaining=0\r\n"
                          b"operation=single-use; outcome=unknown; no retry\r\n"
                          b"gate=verify operation; unblock=provider receipt\r\n"
                          b"inflight=worker; next=check operation; recovery=batch/manifest.json\r\n")
            original = essentials + b"[receipt](receipt.md)\r\n" + b"completed history\r\n" * 1000
            state.write_bytes(original)
            process.write_bytes(b"historical index\r\n")
            cfg = preflight.default_config()
            cfg["record"]["path"] = state.name
            self.assertEqual(preflight.check_limits(root, cfg)["status"], "fail")
            history = root / "batch"
            history.mkdir()
            (history / "README.md").write_bytes(b"Historical record, not current authority\n")
            manifest = []
            for path in (state, process):
                data = path.read_bytes()
                snapshot = history / path.name
                with snapshot.open("xb") as output:
                    output.write(data)
                manifest.append({"original": path.name, "snapshot": snapshot.name, "version": "fixture-v1",
                                 "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
                                 "link_base": "..", "restore_to": path.name})
            (history / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            for item in json.loads((history / "manifest.json").read_text(encoding="utf-8")):
                saved = (history / item["snapshot"]).read_bytes()
                self.assertEqual((len(saved), hashlib.sha256(saved).hexdigest()), (item["bytes"], item["sha256"]))
                self.assertEqual(saved, (root / item["restore_to"]).read_bytes())
            self.assertTrue((history / manifest[0]["link_base"] / "receipt.md").is_file())

            candidate = essentials + b"[receipt](receipt.md)\r\n"
            (history / "candidate.md").write_bytes(candidate)
            expected = hashlib.sha256(original).hexdigest()
            self.assertEqual(hashlib.sha256(state.read_bytes()).hexdigest(), expected)
            marker = original + b"compaction=open; recovery=batch/manifest.json\r\n"
            state.write_bytes(marker)
            expected = hashlib.sha256(marker).hexdigest()  # Includes our own marker.
            # Interrupt after another document switches: the state gate must remain open.
            self.assertEqual(process.read_bytes(), (history / "index.md").read_bytes())
            process.write_bytes(b"[historical, not current authority](batch/README.md)\n")
            self.assertIn(b"compaction=open", state.read_bytes())
            self.assertEqual((history / "current.md").read_bytes(), original)
            concurrent = b"new fact from concurrent writer\r\n"
            state.write_bytes(marker + concurrent)
            self.assertNotEqual(hashlib.sha256(state.read_bytes()).hexdigest(), expected)
            # A stale candidate is rejected; merge new facts before the final state switch.
            self.assertIn(concurrent, state.read_bytes())
            reconciled = candidate + concurrent
            expected = hashlib.sha256(state.read_bytes()).hexdigest()
            self.assertEqual(hashlib.sha256(state.read_bytes()).hexdigest(), expected)
            state.write_bytes(reconciled)  # Sole state switches last.
            for line in essentials.splitlines():
                self.assertIn(line, state.read_bytes())
            self.assertNotIn(b"compaction=open", state.read_bytes())
            self.assertLess(len(state.read_bytes()), 5120)
            checked = preflight.check_limits(root, cfg)
            self.assertEqual(checked["status"], "pass")
            (history / "another-batch.md").write_bytes(b"more archived history\n" * 10000)
            self.assertEqual(preflight.check_limits(root, cfg), checked)
            # An older allowance is recoverable material, never a quota refund.
            older = history / "older.md"
            older.write_bytes(b"used=0; reserved=0; remaining=1\r\n")
            self.assertIn(b"remaining=1", older.read_bytes())
            self.assertIn(b"remaining=0", state.read_bytes())
            self.assertIn(b"outcome=unknown; no retry", state.read_bytes())
            before = {p.relative_to(root): (p.read_bytes(), p.stat().st_mtime_ns)
                      for p in root.rglob("*") if p.is_file()}
            # The protocol's no-change branch: read and verify, create nothing.
            self.assertEqual(preflight.check_limits(root, cfg), checked)
            after = {p.relative_to(root): (p.read_bytes(), p.stat().st_mtime_ns)
                     for p in root.rglob("*") if p.is_file()}
            self.assertEqual(after, before)


GOOD_HANDOFF = (
    "# Handoff 提示词\n\n"
    "> 本文件在每次更新唯一活动状态时原位替换。\n\n"
    "## 交接元数据\n\n"
    "- 对应状态：`.delivery/state.md`（更新：demo-1）\n"
    "- 当前节点：登录页修复；状态：等证据。\n"
    "- 恢复入口：`.delivery/state.md`\n\n"
    "## 可直接粘贴的 Handoff 提示词\n\n"
    "```text\n"
    "请使用 delivery-harness 接续当前工作，先读 .delivery/overlay.md 与 .delivery/state.md。\n"
    "当前进度：登录页修复已完成，等待第一轮复审。\n"
    "唯一目标与下一步：核验复审结论并决定是否合并主线。\n"
    "```\n"
)


@unittest.skipUnless(shutil.which("git"), "git is required")
class HandoffPromptDemo(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Repo(Path(self.tmp.name))
        self.repo.config()
        self.repo.state()

    def tearDown(self):
        self.tmp.cleanup()

    def test_legacy_repo_skips_when_auto_and_absent_then_blocks_when_enabled(self):
        code, checks = self.repo.preflight()
        self.assertEqual((code, checks["p"]["status"]), (0, "skip"))
        self.repo.config(handoff={"enabled": True})
        code, checks = self.repo.preflight()
        self.assertEqual((code, checks["p"]["status"]), (1, "fail"))
        self.assertIn("handoff-missing", kinds(checks["p"]))

    def test_raw_templates_fail_placeholders_then_pass_when_filled(self):
        for language in ("", "en"):
            with self.subTest(language=language or "zh"):
                self.repo.write(
                    ".delivery/handoff.md",
                    (ROOT / "assets" / language / "handoff-prompt.template.md").read_text(encoding="utf-8"),
                )
                code, checks = self.repo.preflight()
                self.assertEqual((code, checks["p"]["status"]), (1, "fail"))
                self.assertIn("handoff-placeholder", kinds(checks["p"]))
        self.repo.write(".delivery/handoff.md", GOOD_HANDOFF)
        code, checks = self.repo.preflight()
        self.assertEqual((code, checks["p"]["status"]), (0, "pass"), checks["p"]["findings"])

    def test_tracked_handoff_must_travel_with_code_and_state_including_readback(self):
        self.repo.write(".delivery/handoff.md", GOOD_HANDOFF)
        self.repo.write("src/app.py", "print('v1')\n")
        self.repo.commit("baseline")
        self.repo.write("src/app.py", "print('v2')\n")
        self.repo.state(evidence=evidence_lines(1))
        code, checks = self.repo.preflight()
        self.assertEqual((code, checks["p"]["status"]), (1, "fail"))
        self.assertIn("handoff-not-in-batch", kinds(checks["p"]))
        self.repo.commit("missing handoff commit")
        code, checks = self.repo.preflight("--readback")
        self.assertEqual((code, checks["i"]["status"]), (1, "fail"))
        self.assertIn("readback-handoff-missing", kinds(checks["i"]))

        self.repo.write("src/app.py", "print('v3')\n")
        self.repo.state(evidence=evidence_lines(2))
        self.repo.write(".delivery/handoff.md", GOOD_HANDOFF.replace("demo-1", "demo-2"))
        code, checks = self.repo.preflight()
        self.assertEqual((code, checks["p"]["status"]), (0, "pass"))
        self.repo.commit("complete batch with handoff")
        code, checks = self.repo.preflight("--readback")
        self.assertEqual((code, checks["i"]["status"]), (0, "pass"))

    def test_untracked_handoff_checks_staleness_secrets_and_soft_budget(self):
        self.repo.config(handoff={"enabled": True, "tracked": False})
        self.repo.write(".delivery/handoff.md", GOOD_HANDOFF)
        self.repo.write("src/app.py", "print('v1')\n")
        self.repo.commit("baseline")
        handoff_file = self.repo.path / ".delivery" / "handoff.md"
        old_ts = handoff_file.stat().st_mtime - 60
        os.utime(handoff_file, (old_ts, old_ts))
        self.repo.write("src/app.py", "print('v2')\n")
        code, checks = self.repo.preflight()
        self.assertEqual((code, checks["p"]["status"]), (1, "fail"))
        self.assertIn("handoff-stale", kinds(checks["p"]))

        self.repo.state(evidence=evidence_lines(1))
        fake_secret = "ghp_" + "A1b2C3d4E5f6G7h8I9j0K1l2"
        self.repo.write(".delivery/handoff.md", GOOD_HANDOFF + "\n" + fake_secret + "\n")
        code, checks = self.repo.preflight()
        self.assertEqual((code, checks["p"]["status"]), (1, "fail"))
        self.assertIn("handoff-secret", kinds(checks["p"]))
        self.assertNotIn(fake_secret, json.dumps(checks["p"]))

        self.repo.write(".delivery/handoff.md", GOOD_HANDOFF + ("x" * 4200) + "\n")
        code, checks = self.repo.preflight()
        self.assertEqual((code, checks["p"]["status"]), (0, "warn"))
        self.assertIn("handoff-soft-byte-budget", kinds(checks["p"]))

        # Updating untracked state.md without updating untracked handoff.md must fail staleness.
        self.repo.write(".delivery/handoff.md", GOOD_HANDOFF)
        handoff_file = self.repo.path / ".delivery" / "handoff.md"
        old_ts = handoff_file.stat().st_mtime - 60
        os.utime(handoff_file, (old_ts, old_ts))
        self.repo.config(record={"path": ".delivery/state.md", "tracked": False},
                         handoff={"enabled": True, "tracked": False})
        self.repo.state(evidence=evidence_lines(2))
        code, checks = self.repo.preflight()
        self.assertEqual((code, checks["p"]["status"]), (1, "fail"))
        self.assertIn("handoff-stale", kinds(checks["p"]))
        self.repo.write(".delivery/handoff.md", GOOD_HANDOFF)
        code, checks = self.repo.preflight()
        self.assertEqual((code, checks["p"]["status"]), (0, "pass"))

    def test_minor_batch_detection_and_prompt_body_edges(self):
        self.repo.write("web/style.css", "a { color: red; }\n")
        self.repo.write(".delivery/handoff.md", GOOD_HANDOFF)
        self.repo.commit("baseline")
        self.repo.write("web/style.css", "a { color: blue; }\n")
        self.repo.state(evidence="- E1 [变更] 2026-10-25 按钮颜色调整；[回执](artifacts/r.md)。\n")
        self.repo.write(".delivery/handoff.md", GOOD_HANDOFF.replace("demo-1", "demo-2"))
        _, checks = self.repo.preflight()
        self.assertIn("minor-batch-evidence", kinds(checks["k"]))

        self.repo.state()
        self.repo.write(".delivery/handoff.md", "# Handoff\n\n> note\n\n```text\n\n```\n")
        _, checks = self.repo.preflight()
        self.assertIn("handoff-prompt-empty", kinds(checks["p"]))

        self.repo.write(".delivery/handoff.md", "# Handoff\n\n```text\n<!-- delivery-harness:start -->\n```\n")
        code, checks = self.repo.preflight()
        self.assertEqual((code, checks["p"]["status"]), (0, "pass"), checks["p"]["findings"])

        # Deleting tracked handoff.md in a code commit must fail readback.
        self.repo.git("rm", "-f", "-q", ".delivery/handoff.md")
        self.repo.write("src/app.py", "print('after drop')\n")
        self.repo.state(evidence=evidence_lines(1))
        self.repo.commit("drop handoff")
        code, checks = self.repo.preflight("--readback")
        self.assertEqual((code, checks["i"]["status"]), (1, "fail"))
        self.assertIn("readback-handoff-missing", kinds(checks["i"]))


GOOD_RESOURCES = (
    "# 项目上传文件与产物登记索引\n\n"
    "## 登记表\n\n"
    "| ID | 类别 | 路径 | 简要内容与介绍 | 来源与时间范围 | 校验与大小 | 保留与状态 |\n"
    "|---|---|---|---|---|---|---|\n"
    "{rows}"
)


@unittest.skipUnless(shutil.which("git"), "git is required")
class ResourceRegistryDemo(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Repo(Path(self.tmp.name))
        self.repo.config()
        self.repo.state()

    def tearDown(self):
        self.tmp.cleanup()

    def test_legacy_repo_skips_then_upload_auto_activates_and_requires_summary(self):
        code, checks = self.repo.preflight()
        self.assertEqual((code, checks["q"]["status"]), (0, "skip"))

        # Uploading a real file into .delivery/uploads/ auto-activates check q.
        self.repo.write(".delivery/uploads/source.csv", "id,amount\n1,100\n")
        code, checks = self.repo.preflight()
        self.assertEqual((code, checks["q"]["status"]), (1, "fail"))
        self.assertIn("resources-missing", kinds(checks["q"]))

        for language in ("", "en"):
            with self.subTest(language=language or "zh"):
                self.repo.write(
                    ".delivery/resources.md",
                    (ROOT / "assets" / language / "resource-index.template.md").read_text(encoding="utf-8"),
                )
                code, checks = self.repo.preflight()
                self.assertEqual((code, checks["q"]["status"]), (1, "fail"))
                self.assertIn("resources-placeholder", kinds(checks["q"]))

        # Bare filename as summary must fail resource-summary-missing.
        self.repo.write(
            ".delivery/resources.md",
            GOOD_RESOURCES.format(
                rows="| R1 | upload-original | `.delivery/uploads/source.csv` | source.csv | 用户上传 2026-12-13 | sha256:abc 16B | active |\n"
            ),
        )
        code, checks = self.repo.preflight()
        self.assertEqual((code, checks["q"]["status"]), (1, "fail"))
        self.assertIn("resource-summary-missing", kinds(checks["q"]))

        # Unregistered artifact entry (e.g. .delivery/artifacts/r.md from Repo.__init__) must block until registered.
        self.repo.write(
            ".delivery/resources.md",
            GOOD_RESOURCES.format(
                rows="| R1 | upload-original | `.delivery/uploads/source.csv` | 原始交易汇总 CSV，包含序号与金额两列，供导入核对。 | 用户上传 2026-12-13 | sha256:abc 16B | active |\n"
            ),
        )
        code, checks = self.repo.preflight()
        self.assertEqual((code, checks["q"]["status"]), (1, "fail"))
        self.assertIn("artifact-unregistered", kinds(checks["q"]))

        # Registering both upload and artifact with brief content summaries passes.
        self.repo.write(".delivery/artifacts/task-a/tmp/scratch.txt", "temp\n")
        self.repo.write(".delivery/artifacts/task-a/retained/backups/old.txt", "bak\n")
        self.repo.write(".delivery/artifacts/task-a/README.md", "# Task A\n")
        self.repo.write(
            ".delivery/resources.md",
            GOOD_RESOURCES.format(
                rows=(
                    "| R1 | upload-original | `.delivery/uploads/source.csv` | 原始交易汇总 CSV，包含序号与金额两列，供导入核对。 | 用户上传 2026-12-13 | sha256:abc 16B | active |\n"
                    "| R2 | artifact-retained | `.delivery/artifacts/r.md` | 门控验证回执占位文件，供测试证据链引用。 | 内部初始化 2026-12-13 | sha256:def 8B | retained |\n"
                    "| R3 | artifact-task | `.delivery/artifacts/task-a/README.md` | 任务 A 产物入口，记录保留项与恢复清单。 | 批次 A 2026-12-13 | 1 file | retained |\n"
                )
            ),
        )
        code, checks = self.repo.preflight()
        self.assertEqual((code, checks["q"]["status"]), (0, "pass"), checks["q"]["findings"])

    def test_broken_paths_secrets_and_minor_batch_interaction(self):
        self.repo.write(
            ".delivery/resources.md",
            GOOD_RESOURCES.format(
                rows=(
                    "| R1 | artifact-retained | `.delivery/artifacts/r.md` | 门控验证回执占位文件，供证据链核对。 | 初始化 | 8B | retained |\n"
                    "| R2 | upload-original | `.delivery/uploads/gone.csv` | 已不存在的占位路径测试行。 | 初始化 | 0B | active |\n"
                )
            ),
        )
        code, checks = self.repo.preflight()
        self.assertEqual((code, checks["q"]["status"]), (1, "fail"))
        self.assertIn("resource-broken-path", kinds(checks["q"]))

        # Marking row retired permits the file to be absent after authorized cleanup.
        self.repo.write(
            ".delivery/resources.md",
            GOOD_RESOURCES.format(
                rows=(
                    "| R1 | artifact-retained | `.delivery/artifacts/r.md` | 门控验证回执占位文件，供证据链核对。 | 初始化 | 8B | retained |\n"
                    "| R2 | upload-original | `.delivery/uploads/gone.csv` | 已清理的历史输入文件记录。 | 初始化 | 0B | retired |\n"
                )
            ),
        )
        code, checks = self.repo.preflight()
        self.assertEqual((code, checks["q"]["status"]), (0, "pass"), checks["q"]["findings"])

        fake_secret = "ghp_" + "Z9y8X7w6V5u4T3s2R1q0P9o8"
        self.repo.write(
            ".delivery/resources.md",
            GOOD_RESOURCES.format(
                rows=(
                    "| R1 | artifact-retained | `.delivery/artifacts/r.md` | 门控验证回执占位文件，供证据链核对。 | 初始化 | 8B | retained |\n"
                    f"| R2 | project-doc | `.delivery/artifacts/r.md` | 含测试凭据 {fake_secret} 的错误登记行。 | 初始化 | 8B | active |\n"
                )
            ),
        )
        code, checks = self.repo.preflight()
        self.assertEqual((code, checks["q"]["status"]), (1, "fail"))
        self.assertIn("resources-secret", kinds(checks["q"]))
        self.assertNotIn(fake_secret, json.dumps(checks["q"]))

        # Updating .delivery/resources.md alongside minor_paths must still trigger check k minor-batch-evidence.
        self.repo.write("web/style.css", "a { color: red; }\n")
        self.repo.write(
            ".delivery/resources.md",
            GOOD_RESOURCES.format(
                rows="| R1 | artifact-retained | `.delivery/artifacts/r.md` | 门控验证回执占位文件，供证据链核对。 | 初始化 | 8B | retained |\n"
            ),
        )
        self.repo.commit("baseline")
        self.repo.write("web/style.css", "a { color: blue; }\n")
        self.repo.state(evidence="- E1 [变更] 2026-12-13 样式微调；[回执](artifacts/r.md)。\n")
        self.repo.write(
            ".delivery/resources.md",
            GOOD_RESOURCES.format(
                rows="| R1 | artifact-retained | `.delivery/artifacts/r.md` | 门控验证回执占位文件，供测试微调批次复核。 | 初始化 | 8B | retained |\n"
            ),
        )
        _, checks = self.repo.preflight()
        self.assertIn("minor-batch-evidence", kinds(checks["k"]))

        # Deleted retired row must not mask a newly added unregistered artifact in the same directory.
        self.repo.write(".delivery/artifacts/task-a/new.md", "new active artifact\n")
        self.repo.write(
            ".delivery/resources.md",
            GOOD_RESOURCES.format(
                rows=(
                    "| R1 | artifact-retained | `.delivery/artifacts/r.md` | 门控验证回执占位文件，供证据链核对。 | 初始化 | 8B | retained |\n"
                    "| R2 | artifact-task | `.delivery/artifacts/task-a/old.md` | 已退役清理的旧任务记录文件。 | 初始化 | 0B | 已退役 |\n"
                )
            ),
        )
        code, checks = self.repo.preflight()
        self.assertEqual((code, checks["q"]["status"]), (1, "fail"))
        self.assertIn("artifact-unregistered", kinds(checks["q"]))

        # Bare relative path as summary must fail resource-summary-missing.
        self.repo.write(
            ".delivery/resources.md",
            GOOD_RESOURCES.format(
                rows="| R1 | artifact-retained | `.delivery/artifacts/r.md` | .delivery/artifacts/r.md | 初始化 | 8B | retained |\n"
            ),
        )
        code, checks = self.repo.preflight()
        self.assertEqual((code, checks["q"]["status"]), (1, "fail"))
        self.assertIn("resource-summary-missing", kinds(checks["q"]))


class StallProbeDemo(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def run_probe(self, *args):
        proc = subprocess.run(
            [sys.executable, "-B", "-X", "utf8", str(STALL_PROBE), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        payload = json.loads(proc.stdout) if "--json" in args and proc.stdout.strip() else None
        return proc.returncode, payload, proc.stderr

    def test_active_completed_and_redaction_paths(self):
        log = self.root / "active.log"
        log.write_text("step 1 running\n", encoding="utf-8")
        os.utime(log, (1015.0, 1015.0))
        code, data, _ = self.run_probe(
            "--log", str(log), "--started-at", "1000", "--now", "1020", "--json"
        )
        self.assertEqual((code, data["state"], data["recommended_action"]), (0, "running_active", "continue_wait"))

        done_log = self.root / "done.log"
        done_log.write_text("connecting...\nSTATUS_OK ready\n", encoding="utf-8")
        os.utime(done_log, (1010.0, 1010.0))
        code, data, _ = self.run_probe(
            "--log", str(done_log), "--started-at", "1000", "--now", "1095",
            "--done-pattern", r"STATUS_OK", "--json",
        )
        self.assertEqual((code, data["state"], data["recommended_action"]), (0, "completed_in_log", "collect_result_and_continue"))

        tok_bearer = "Bearer " + "syn_" + "0" * 24
        tok_gh = "ghp_" + "A" * 36
        secret_log = self.root / "secret.log"
        secret_log.write_text(f"auth={tok_bearer}\nkey={tok_gh}\n", encoding="utf-8")
        os.utime(secret_log, (1005.0, 1005.0))
        code, data, _ = self.run_probe(
            "--log", str(secret_log), "--started-at", "1000", "--now", "1080",
            "--side-effect", "readonly", "--json",
        )
        self.assertEqual((code, data["state"]), (1, "stalled_silent_tail"))
        self.assertEqual(data["recommended_action"], "terminate_and_retry_bounded")
        raw_out = json.dumps(data)
        self.assertNotIn("syn_" + "0" * 24, raw_out)
        self.assertNotIn(tok_gh, raw_out)
        self.assertIn("[REDACTED]", data["log"]["tail_excerpt"])
        self.assertGreaterEqual(data["log"]["redactions_count"], 2)

    def test_boilerplate_empty_log_side_effects_and_elevated_approval(self):
        noise_log = self.root / "noise.log"
        noise_log.write_text(
            "尝试对“FileSystem”提供程序执行 InitializeDefaultDrives 操作失败。\n\n",
            encoding="utf-8",
        )
        cases = (
            ("readonly", False, False, "terminate_and_retry_bounded"),
            ("idempotent", False, False, "terminate_reconcile_then_retry_bounded"),
            ("non-idempotent", False, False, "terminate_and_reconcile_readonly"),
            ("readonly", True, True, "check_pending_approval_or_escalate"),
        )
        for side_effect, elevated, expected_approval, expected_action in cases:
            with self.subTest(side_effect=side_effect, elevated=elevated):
                args = [
                    "--log", str(noise_log), "--started-at", "1000", "--now", "1075",
                    "--side-effect", side_effect, "--json",
                ]
                if elevated:
                    args.append("--elevated")
                code, data, _ = self.run_probe(*args)
                self.assertEqual(code, 1)
                self.assertEqual(data["state"], "stalled_empty_log")
                self.assertEqual(data["log"]["meaningful_bytes"], 0)
                self.assertEqual(data["approval_prompt_suspected"], expected_approval)
                self.assertEqual(data["recommended_action"], expected_action)

    def test_prompt_superseded_timeout_ceiling_and_cli_edges(self):
        prompt_log = self.root / "prompt.log"
        prompt_log.write_text("Are you sure you want to continue connecting (yes/no)?\n", encoding="utf-8")
        os.utime(prompt_log, (1005.0, 1005.0))
        code, data, _ = self.run_probe(
            "--log", str(prompt_log), "--started-at", "1000", "--now", "1010",
            "--side-effect", "readonly", "--json",
        )
        self.assertEqual((code, data["state"], data["recommended_action"]),
                         (1, "stalled_interactive_prompt", "terminate_and_retry_bounded"))

        code, data, _ = self.run_probe(
            "--log", str(prompt_log), "--started-at", "1000", "--now", "1010",
            "--evidence-sufficient", "--json",
        )
        self.assertEqual((code, data["state"], data["recommended_action"]),
                         (1, "superseded_by_existing_evidence", "terminate_and_reuse_existing_evidence"))

        hard_log = self.root / "hard.log"
        hard_log.write_text("still busy\n", encoding="utf-8")
        os.utime(hard_log, (1290.0, 1290.0))
        code, data, _ = self.run_probe(
            "--log", str(hard_log), "--started-at", "1000", "--now", "1305",
            "--side-effect", "readonly", "--attempts", "2", "--max-attempts", "2", "--json",
        )
        self.assertEqual((code, data["state"], data["recommended_action"]),
                         (1, "timed_out_hard", "terminate_and_escalate_to_user"))

        bad_num_code, _, _ = self.run_probe("--silent-seconds", "-1", "--json")
        bad_re_code, _, _ = self.run_probe("--done-pattern", "[unclosed", "--json")
        self.assertEqual((bad_num_code, bad_re_code), (2, 2))

        ver = subprocess.run(
            [sys.executable, "-B", "-X", "utf8", str(STALL_PROBE), "--version"],
            capture_output=True, text=True, encoding="utf-8", check=True,
        ).stdout.strip()
        skill_text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn(f"Version: `{ver}`", skill_text)

    def test_quoted_json_secrets_nan_oserror_active_passphrase_and_tail_cap(self):
        q_pw = "hunter2_" + "demo"
        q_sec = "mysecret_" + "xyz"
        json_key = "abc123_" + "demo99"
        tok_basic = "Basic " + "dXNlcjpwYXNz" + "MTIzNA=="
        tok_slack = "xoxb-" + "1234567890-abcdef"
        q_log = self.root / "quoted_secrets.log"
        q_log.write_text(
            f'password="{q_pw}"\nsecret=\'{q_sec}\'\n{{"api_key": "{json_key}"}}\n'
            f"auth: {tok_basic}\nslack={tok_slack}\n",
            encoding="utf-8",
        )
        os.utime(q_log, (1005.0, 1005.0))
        code, data, _ = self.run_probe(
            "--log", str(q_log), "--started-at", "1000", "--now", "1080",
            "--side-effect", "readonly", "--json",
        )
        self.assertEqual(code, 1)
        raw_out = json.dumps(data)
        for leaked in (q_pw, q_sec, json_key, "dXNlcjpwYXNz", tok_slack):
            self.assertNotIn(leaked, raw_out)
        self.assertGreaterEqual(data["log"]["redactions_count"], 5)

        nan_now_code, _, _ = self.run_probe("--now", "nan", "--json")
        nan_thr_code, _, _ = self.run_probe("--silent-seconds", "nan", "--json")
        inf_thr_code, _, _ = self.run_probe("--max-seconds", "inf", "--json")
        dir_code, _, _ = self.run_probe("--log", str(self.root), "--json")
        self.assertEqual((nan_now_code, nan_thr_code, inf_thr_code, dir_code), (2, 2, 2, 2))

        active_pw = self.root / "active_passphrase.log"
        active_pw.write_text("Loaded key (no passphrase)\n" + ("X" * 5000) + "\n", encoding="utf-8")
        os.utime(active_pw, (1019.5, 1019.5))
        code, data, _ = self.run_probe(
            "--log", str(active_pw), "--started-at", "1000", "--now", "1020", "--json",
        )
        self.assertEqual((code, data["state"], data["recommended_action"]), (0, "running_active", "continue_wait"))
        self.assertLessEqual(len(data["log"]["tail_excerpt"]), 4020)
        self.assertTrue(data["log"]["tail_excerpt"].startswith("...[truncated]\n"))


if __name__ == "__main__":
    unittest.main()
