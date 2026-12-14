"""Repository-only structural checks; these do not prove semantic/runtime safety.

Run: python -m unittest discover -s tests -v
Report soft template sizes separately: python tests/test_document_contract.py --sizes
No installed dependency beyond Python's standard library; inventory uses local Git.
"""

import html
from pathlib import Path
import re
import subprocess
import sys
import unittest
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
LANGUAGES = (Path(), Path("en"))
SECTIONS = {"ownership", "reading", "triggers", "procedure", "recovery", "verification"}
DESTINATION = r'(<[^>\n]+>|(?:\\.|[^\s()]|\([^()\n]*\))+)'
INLINE_LINK = re.compile(r'\[[^\]\n]*\]\(\s*' + DESTINATION + r'(?:\s+[\'\"][^\n]*?[\'\"])?\s*\)')
REFERENCE = re.compile(r'^ {0,3}\[[^\]\n]+\]:\s*' + DESTINATION, re.M)
EXPLICIT_ANCHOR = re.compile(r'<a\b[^>]*\b(?:id|name)\s*=\s*[\'\"]([^\'\"]+)[\'\"]', re.I)


def prose(markdown):
    """Remove comments and fenced examples, preserving headings/line boundaries."""
    lines, fence = [], None
    for line in re.sub(r"<!--.*?-->", "", markdown, flags=re.S).splitlines():
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if fence:
            if marker and marker[1][0] == fence[0] and len(marker[1]) >= len(fence) and not marker[2].strip():
                fence = None
            lines.append("")
        elif marker:
            fence = marker[1]
            lines.append("")
        else:
            lines.append(line)
    return "\n".join(lines)


def anchors(markdown):
    """Explicit anchors and GitHub-style ATX/setext heading slugs, with duplicates."""
    text = prose(markdown)
    found, used = set(EXPLICIT_ANCHOR.findall(text)), set()
    lines = text.splitlines()
    for i, line in enumerate(lines):
        heading = re.match(r"^ {0,3}#{1,6}\s+(.+?)\s*#*\s*$", line)
        title = heading[1] if heading else None
        if title is None and line.strip() and i + 1 < len(lines) and re.fullmatch(r" {0,3}(?:=+|-+)\s*", lines[i + 1]):
            title = line.strip()
        if title is None:
            continue
        title = re.sub(r"!?\[([^\]]+)\]\([^)]*\)", r"\1", title)
        title = html.unescape(re.sub(r"<[^>]*>", "", title))
        base = re.sub(r"[^\w\s-]", "", title.lower()).replace(" ", "-")
        slug, suffix = base, 0
        while slug in used:
            suffix += 1
            slug = f"{base}-{suffix}"
        used.add(slug)
        found.add(slug)
    return found


def local_links(source, markdown):
    text = re.sub(r"(`+).*?\1(?!`)", "", prose(markdown), flags=re.S)
    for pattern in (INLINE_LINK, REFERENCE):
        for match in pattern.finditer(text):
            destination = html.unescape(match[1].strip("<>"))
            if re.search(r"\{\{|\}\}|\$\{|<[^>]+>", destination):
                continue  # Downstream paths are filled when a template is adopted.
            destination = re.sub(r"\\([^\w\s])", r"\1", destination)
            parsed = urlsplit(destination)
            if parsed.scheme or parsed.netloc:
                continue
            path = unquote(parsed.path)
            target = (source.parent / path).resolve() if path else source
            yield target, unquote(parsed.fragment), destination


def public_markdown():
    result = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z", "--", "*.md"],
        cwd=ROOT, check=True, stdout=subprocess.PIPE,
    )
    paths = {Path(name.decode("utf-8")) for name in result.stdout.split(b"\0") if name}
    return sorted(ROOT / p for p in paths if not {".delivery", ".git"}.intersection(p.parts) and (ROOT / p).is_file())


class DocumentContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.documents = {p: p.read_text(encoding="utf-8") for p in public_markdown()}
        cls.links = {p: list(local_links(p, text)) for p, text in cls.documents.items()}

    def test_local_files_and_fragments(self):
        self.assertTrue(self.documents, "No public Markdown discovered")
        for source, links in self.links.items():
            for target, fragment, destination in links:
                with self.subTest(source=str(source.relative_to(ROOT)), link=destination):
                    self.assertTrue(target.exists(), f"Missing target: {target}")
                    if fragment and target.suffix.lower() == ".md" and target.is_file():
                        self.assertIn(fragment, anchors(target.read_text(encoding="utf-8")),
                                      f"Missing anchor: {destination}")

    def test_bilingual_counterparts(self):
        for directory, templates_only in (("references", False), ("assets", True)):
            root = ROOT / directory
            counterparts = []
            for language in LANGUAGES:
                base = root / language
                files = {p.relative_to(base) for p in self.documents if p.is_relative_to(base)}
                files = {p for p in files if p.parts[0] != "en"
                         and (not templates_only or p.name.endswith(".template.md"))}
                counterparts.append(files)
            chinese, english = counterparts
            allowed = {Path("index.md")} if directory == "references" else set()
            with self.subTest(directory=directory):
                self.assertEqual(chinese - english, set(), "Missing English counterpart")
                self.assertEqual(english - chinese - allowed, set(), "Missing Chinese counterpart")

    def test_state_template_matches_distributed_skeleton(self):
        for language in LANGUAGES:
            base = ROOT / "assets" / language
            template = base / "harness-state.template.md"
            skeleton = base / "delivery-skeleton/.delivery/state.md"
            with self.subTest(language=str(language)):
                self.assertTrue(template.is_file(), f"Missing template: {template}")
                self.assertTrue(skeleton.is_file(), f"Missing skeleton: {skeleton}")
                self.assertEqual(template.read_bytes(), skeleton.read_bytes(), "State copy drift")

    def test_handoff_template_matches_distributed_skeleton(self):
        for language in LANGUAGES:
            base = ROOT / "assets" / language
            template = base / "handoff-prompt.template.md"
            skeleton = base / "delivery-skeleton/.delivery/handoff.md"
            with self.subTest(language=str(language)):
                self.assertTrue(template.is_file(), f"Missing template: {template}")
                self.assertTrue(skeleton.is_file(), f"Missing skeleton: {skeleton}")
                self.assertEqual(template.read_bytes(), skeleton.read_bytes(), "Handoff copy drift")

    def test_resource_index_template_matches_distributed_skeleton(self):
        for language in LANGUAGES:
            base = ROOT / "assets" / language
            template = base / "resource-index.template.md"
            skeleton = base / "delivery-skeleton/.delivery/resources.md"
            with self.subTest(language=str(language)):
                self.assertTrue(template.is_file(), f"Missing template: {template}")
                self.assertTrue(skeleton.is_file(), f"Missing skeleton: {skeleton}")
                self.assertEqual(template.read_bytes(), skeleton.read_bytes(), "Resource index copy drift")

    def test_lifecycle_navigation_and_compatibility(self):
        for language in LANGUAGES:
            base = ROOT / "references" / language
            lifecycle, core, execution = (base / name for name in ("context-lifecycle.md", "core.md", "execution.md"))
            with self.subTest(language=str(language)):
                for path in (lifecycle, core, execution):
                    self.assertIn(path, self.documents, f"Missing public document: {path}")
                self.assertFalse(SECTIONS - anchors(self.documents[lifecycle]), "Missing lifecycle section anchors")
                self.assertIn(lifecycle, {target for target, _, _ in self.links[core]},
                              "Core must expose the lifecycle entry")
                self.assertIn("state-size", anchors(self.documents[execution]), "Legacy fragment must remain valid")
                self.assertIn(lifecycle, {target for target, _, _ in self.links[execution]},
                              "Legacy execution reference must route to lifecycle")

    def test_install_payload_has_one_skill_entry(self):
        entries = []
        for name in ("SKILL.md", "agents", "assets", "references"):
            root = ROOT / name
            self.assertTrue(root.exists(), f"Missing install root: {name}")
            paths = [root] if root.is_file() else root.rglob("SKILL.md")
            entries.extend(p.relative_to(ROOT).as_posix() for p in paths if p.is_file() and p.name == "SKILL.md")
        self.assertEqual(sorted(entries), ["SKILL.md"], "Nested Skill entry in the four-root payload")

    def test_action_routes_reach_record_and_commit_gates(self):
        """The on-demand contracts must be reachable from their action entry points."""
        for language in LANGUAGES:
            base = ROOT / "references" / language
            gates = base / "gates.md"
            routes = {
                base / "execution.md": {"formal-record-consistency", "commit-object-readback"},
                base / "project-initialization.md": {"formal-record-consistency"},
                base / "github.md": {"commit-history-coverage"},
            }
            required = set().union(*routes.values())
            with self.subTest(language=str(language)):
                self.assertFalse(required - anchors(self.documents[gates]),
                                 "Missing canonical record/commit gate anchors")
            for source, fragments in routes.items():
                linked = {fragment for target, fragment, _ in self.links[source] if target == gates}
                with self.subTest(source=str(source.relative_to(ROOT))):
                    self.assertFalse(fragments - linked, "Action entry does not route to its gate")


class CodeStructureRoute(unittest.TestCase):
    def test_code_structure_reads_require_a_graph_tool(self):
        for language in LANGUAGES:
            base = ROOT / "references" / language
            routing = (base / "capability-routing.md").read_text(encoding="utf-8")
            config = (base / "routing-configuration.md").read_text(encoding="utf-8")
            core = (base / "core.md").read_text(encoding="utf-8")
            with self.subTest(language=str(language)):
                self.assertIn("code-structure", anchors(routing))
                for tool in ("codebase-memory", "codegraph", "search_graph", "trace_path", "codegraph_explore"):
                    self.assertIn(tool, routing)
                self.assertRegex(config, r"code-discovery[，,] ?required \| codebase-memory MCP > codegraph MCP")
                self.assertIn("(capability-routing.md)", core)


class DocCompactionRoute(unittest.TestCase):
    def test_doc_compaction_routes_skill_and_defines_missing_fallback(self):
        for language in LANGUAGES:
            is_en = language == Path("en")
            base = ROOT / "references" / language
            routing = (base / "capability-routing.md").read_text(encoding="utf-8")
            catalog = (base / "capability-catalog.md").read_text(encoding="utf-8")
            lifecycle = (base / "context-lifecycle.md").read_text(encoding="utf-8")
            config = (base / "routing-configuration.md").read_text(encoding="utf-8")
            init = (base / "project-initialization.md").read_text(encoding="utf-8")
            execution = (base / "execution.md").read_text(encoding="utf-8")
            core = (base / "core.md").read_text(encoding="utf-8")
            with self.subTest(language=str(language)):
                self.assertIn("doc-compaction", anchors(routing))
                self.assertIn("doc-context-compaction", anchors(catalog))
                self.assertIn("doc-context-compaction", routing)
                self.assertIn("(context-lifecycle.md)", routing)
                self.assertIn("(capability-catalog.md#doc-context-compaction)", routing)
                self.assertIn("git show", routing)
                if is_en:
                    self.assertIn("doc compaction -> built-in lifecycle procedure (context-lifecycle)", routing)
                    self.assertIn("must not install silently", routing)
                    self.assertIn("never invent", routing)
                    self.assertIn("doc compaction", core)
                else:
                    self.assertIn("文档压缩 -> 内置收敛流程（context-lifecycle）", routing)
                    self.assertIn("不静默安装", routing)
                    self.assertIn("不编造", routing)
                    self.assertIn("文档压缩", core)
                self.assertIn("(capability-routing.md#doc-compaction)", lifecycle)
                self.assertIn("doc-context-compaction", lifecycle)
                self.assertRegex(config, r"doc-compaction[，,] ?optional \| doc-context-compaction")
                self.assertIn("(context-lifecycle.md)", config)
                self.assertIn("(capability-routing.md#doc-compaction)", init)
                self.assertIn("(capability-routing.md#doc-compaction)", execution)
                self.assertIn("(capability-routing.md)", core)
                self.assertIn("context-lifecycle.md#triggers", core)
                self.assertNotIn("(capability-catalog.md)", core)


class HandoffPromptContract(unittest.TestCase):
    def test_both_languages_document_and_link_handoff_prompt(self):
        for language in LANGUAGES:
            is_en = language == Path("en")
            base = ROOT / "references" / language
            assets_base = ROOT / "assets" / language
            readme = ROOT / ("README.en.md" if is_en else "README.md")
            with self.subTest(language=str(language)):
                self.assertIn("handoff-prompt.template.md", (base / "project-initialization.md").read_text(encoding="utf-8"))
                self.assertIn("handoff-prompt.template.md", (base / "agent-config.md").read_text(encoding="utf-8"))
                self.assertIn("handoff-prompt.template.md", (assets_base / "delivery-skeleton.template.md").read_text(encoding="utf-8"))
                self.assertIn("{{HANDOFF_PROMPT_PATH}}", (assets_base / "project-overlay.template.md").read_text(encoding="utf-8"))
                for path in (
                    readme,
                    base / "core.md",
                    base / "execution.md",
                    base / "gates.md",
                    base / "context-lifecycle.md",
                    base / "project-initialization.md",
                    base / "preflight.md",
                ):
                    text = path.read_text(encoding="utf-8")
                    self.assertIn(".delivery/handoff.md", text, str(path))


class ResourceIndexContract(unittest.TestCase):
    def test_both_languages_document_and_link_resource_registry(self):
        for language in LANGUAGES:
            is_en = language == Path("en")
            base = ROOT / "references" / language
            assets_base = ROOT / "assets" / language
            readme = ROOT / ("README.en.md" if is_en else "README.md")
            with self.subTest(language=str(language)):
                self.assertIn("resource-index.template.md", (base / "project-initialization.md").read_text(encoding="utf-8"))
                self.assertIn("resource-index.template.md", (base / "agent-config.md").read_text(encoding="utf-8"))
                self.assertIn("resource-index.template.md", (assets_base / "delivery-skeleton.template.md").read_text(encoding="utf-8"))
                self.assertIn("{{RESOURCE_INDEX_PATH}}", (assets_base / "project-overlay.template.md").read_text(encoding="utf-8"))
                execution_text = (base / "execution.md").read_text(encoding="utf-8")
                gates_text = (base / "gates.md").read_text(encoding="utf-8")
                if is_en:
                    self.assertIn("brief summary", execution_text.lower())
                    self.assertIn("rebuild", execution_text.lower())
                    self.assertIn("brief content summary", gates_text.lower())
                else:
                    self.assertIn("简要内容与介绍", execution_text)
                    self.assertIn("重建", execution_text)
                    self.assertIn("简要内容与介绍", gates_text)
                for path in (
                    readme,
                    base / "execution.md",
                    base / "gates.md",
                    base / "context-lifecycle.md",
                    base / "project-initialization.md",
                    base / "preflight.md",
                ):
                    text = path.read_text(encoding="utf-8")
                    self.assertIn(".delivery/resources.md", text, str(path))


class StallRecoveryContract(unittest.TestCase):
    def test_both_languages_document_and_link_stall_recovery(self):
        for language in LANGUAGES:
            is_en = language == Path("en")
            base = ROOT / "references" / language
            assets_base = ROOT / "assets" / language
            readme = ROOT / ("README.en.md" if is_en else "README.md")
            with self.subTest(language=str(language)):
                debugging_text = (base / "debugging.md").read_text(encoding="utf-8")
                self.assertIn("stall-recovery", anchors(debugging_text))
                self.assertIn("stall_probe.py", debugging_text)
                for term in (
                    "readonly",
                    "idempotent",
                    "non-idempotent",
                    "approval_prompt_suspected",
                    "check_pending_approval_or_escalate",
                ):
                    self.assertIn(term, debugging_text)
                if is_en:
                    self.assertIn("same-session", debugging_text.lower())
                    self.assertIn("sub-sessions", debugging_text.lower())
                else:
                    self.assertIn("同会话", debugging_text)
                    self.assertIn("无子会话", debugging_text)
                self.assertIn("debugging.md#stall-recovery", (base / "execution.md").read_text(encoding="utf-8"))
                self.assertIn("debugging.md#stall-recovery", (base / "agent-config.md").read_text(encoding="utf-8"))
                self.assertIn("{{WATCHDOG_POLICY}}", (assets_base / "project-overlay.template.md").read_text(encoding="utf-8"))
                readme_text = readme.read_text(encoding="utf-8")
                self.assertIn("stall_probe.py", readme_text)
                self.assertIn("debugging.md#stall-recovery", readme_text)


def report_sizes():
    print("Soft template targets only; exceeding them does not fail a check. Tokens are not measured.")
    budgets = {"harness-state": 80, "handoff-prompt": 40, "resource-index": 40, "process-index": 30, "evidence-summary": 50, "artifact-readme": 30}
    for language in LANGUAGES:
        for name, target in budgets.items():
            path = ROOT / "assets" / language / f"{name}.template.md"
            if path.is_file():
                data = path.read_bytes()
                lines = len(data.splitlines())
                print(f"{path.relative_to(ROOT)}: {lines} physical lines, {len(data)} bytes; "
                      f"soft line target {target}")


if __name__ == "__main__":
    if sys.argv[1:] == ["--sizes"]:
        report_sizes()
    else:
        unittest.main()
