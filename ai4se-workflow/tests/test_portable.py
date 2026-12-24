"""独立包的机械验证；不调用 AI，也不代表客户端原生事件已送达。"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[1]
FIRST_TURN_PROMPT = (
    "涉及设计、实现、验证、接续或改进项目时，先读取 flow-work-item 技能正文及其方法入口，"
    "按其中路由与用户授权推进；用户只要求讨论时不写文件。"
)


class PortableTest(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name) / "different-project"
        self.root.mkdir()

    def enable(self, name: str = "first", directory: str = ".agents/work") -> Path:
        agents = self.root / ".agents"
        agents.mkdir(exist_ok=True)
        (agents / "ai4se-workflow.enabled").touch()
        work = self.root / directory / name
        work.mkdir(parents=True)
        (work / "brief.md").write_text(
            f"---\nid: {name}\ntitle: Test\ntier: change\nstatus: active\n---\n"
        )
        return work

    def rule(self, text: str = "a result") -> None:
        folder = self.root / "docs/architecture/business"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "orders.md").write_text(f"| R1 | {text} |\n")

    def hook(self, event: str = "PostToolUse", diagnostic: str = "", **extra: object) -> str:
        payload = {"hook_event_name": event, "cwd": str(self.root), "session_id": "test"}
        payload.update(extra)
        result = subprocess.run(
            [sys.executable, str(PACKAGE / "hooks/next_step.py"), "native"],
            input=json.dumps(payload),
            text=True,
            capture_output=True,
            check=True,
        )
        if diagnostic:
            self.assertIn(diagnostic, result.stderr)
        else:
            self.assertEqual(result.stderr, "")
        return result.stdout

    def git(self, *args: str) -> str:
        return subprocess.run(
            ["git", *args],
            cwd=self.root,
            text=True,
            capture_output=True,
            check=True,
        ).stdout

    def test_disabled_empty_directory_has_no_side_effects(self) -> None:
        before = list(self.root.rglob("*"))
        self.assertEqual(self.hook(), "")
        self.assertEqual(self.hook("SessionStart", source="compact"), "")
        self.assertEqual(list(self.root.rglob("*")), before)

    def test_startup_first_turn_entry_is_fixed_without_project_files(self) -> None:
        before = list(self.root.rglob("*"))

        output = json.loads(self.hook("SessionStart", source="startup"))

        self.assertEqual(
            output["hookSpecificOutput"],
            {"hookEventName": "SessionStart", "additionalContext": FIRST_TURN_PROMPT},
        )
        self.assertEqual(list(self.root.rglob("*")), before)

    def test_standard_session_start_returns_first_turn_prompt_without_writes(self) -> None:
        before = list(self.root.rglob("*"))
        result = subprocess.run(
            [sys.executable, str(PACKAGE / "hooks/next_step.py"), "standard"],
            input=json.dumps(
                {"hook_event_name": "SessionStart", "cwd": str(self.root), "session_id": "test"}
            ),
            text=True,
            capture_output=True,
            check=True,
        )

        self.assertEqual(json.loads(result.stdout), {"additional_context": FIRST_TURN_PROMPT})
        self.assertEqual(list(self.root.rglob("*")), before)

    def test_docs_work_receives_reminder_and_compact_in_the_same_record(self) -> None:
        work = self.enable(directory="docs/work")
        self.rule()

        for event, extra in (("PostToolUse", {}), ("SessionStart", {"source": "compact"})):
            with self.subTest(event=event):
                output = self.hook(event, **extra)
                self.assertIn("docs/work/first", output)
        self.assertFalse((self.root / ".agents/work").exists())
        state = json.loads((work / "scratch/rule-next-step.json").read_text())
        (work / "journal.md").write_text(f"<!-- rule-self-check: {state['notified']} -->")
        self.assertEqual(self.hook(), "")
        self.assertEqual(self.hook("Stop"), "")

    def test_docs_work_with_readonly_agents_directory_needs_no_permission_change(self) -> None:
        work = self.enable(directory="docs/work")
        self.rule()
        agents = self.root / ".agents"
        agents.chmod(0o555)
        self.addCleanup(agents.chmod, 0o755)

        output = self.hook()

        self.assertIn("docs/work/first/journal.md", output)
        self.assertTrue((work / "scratch/rule-next-step.json").is_file())
        self.assertEqual(agents.stat().st_mode & 0o777, 0o555)
        self.assertEqual([p.name for p in agents.iterdir()], ["ai4se-workflow.enabled"])

    def test_unborn_default_branch_finds_docs_work_from_a_subdirectory(self) -> None:
        self.git("init", "-q", "-b", "main")
        self.enable(directory="docs/work")
        self.rule()
        child = self.root / "source"
        child.mkdir()

        output = self.hook(cwd=str(child))

        self.assertIn("docs/work/first/journal.md", output)
        self.assertFalse((self.root / ".agents/work").exists())

    def test_explicit_docs_branch_selects_only_its_record(self) -> None:
        self.git("init", "-q", "-b", "work/first")
        visible = self.enable(directory="docs/work")
        hidden = self.enable("second")
        self.rule()

        output = self.hook()

        self.assertIn("docs/work/first/journal.md", output)
        self.assertTrue((visible / "scratch/rule-next-step.json").exists())
        self.assertFalse((hidden / "scratch").exists())

    def test_docs_work_without_enable_marker_is_untouched(self) -> None:
        self.enable(directory="docs/work")
        (self.root / ".agents/ai4se-workflow.enabled").unlink()
        self.rule()
        before = sorted(str(p.relative_to(self.root)) for p in self.root.rglob("*"))

        self.assertEqual(self.hook(), "")
        self.assertEqual(self.hook("SessionStart", source="compact"), "")

        self.assertEqual(
            sorted(str(p.relative_to(self.root)) for p in self.root.rglob("*")), before
        )

    def test_duplicate_branch_records_are_not_chosen_or_copied(self) -> None:
        self.git("init", "-q", "-b", "work/first")
        hidden = self.enable()
        visible = self.enable(directory="docs/work")
        self.rule()

        output = self.hook(diagnostic="未能唯一定位当前工作记录")

        self.assertEqual(output, "")
        self.assertFalse((hidden / "scratch").exists())
        self.assertFalse((visible / "scratch").exists())

    def test_active_items_across_both_record_locations_are_not_guessed(self) -> None:
        hidden = self.enable()
        visible = self.enable("second", directory="docs/work")
        self.rule()

        output = self.hook("SessionStart", diagnostic="未能唯一定位当前工作记录", source="compact")

        self.assertEqual(output, "")
        self.assertFalse((hidden / "scratch").exists())
        self.assertFalse((visible / "scratch").exists())

    def test_docs_work_without_frontmatter_explains_the_fallback_without_writing(self) -> None:
        work = self.enable(directory="docs/work")
        (work / "brief.md").write_text("# A free-form work note\n")
        self.rule()

        output = self.hook(diagnostic="先直接阅读同一 brief/journal 自检")

        self.assertEqual(output, "")
        self.assertFalse((work / "scratch").exists())

    def test_unwritable_record_reports_manual_continuation_without_changing_permissions(
        self,
    ) -> None:
        work = self.enable(directory="docs/work")
        self.rule()
        work.chmod(0o555)
        self.addCleanup(work.chmod, 0o755)

        output = self.hook(diagnostic="自动提醒未完成")

        self.assertEqual(output, "")
        self.assertFalse((work / "scratch").exists())
        self.assertEqual(work.stat().st_mode & 0o777, 0o555)

    def test_no_git_single_active_item_can_receive_and_complete_self_check(self) -> None:
        work = self.enable()
        self.rule()
        child = self.root / "subdirectory"
        child.mkdir()
        output = self.hook(cwd=str(child))
        self.assertIn("orders:R1", output)
        state = json.loads((work / "scratch/rule-next-step.json").read_text())
        (work / "journal.md").write_text(f"<!-- rule-self-check: {state['notified']} -->")
        self.assertEqual(self.hook(), "")
        self.assertFalse((self.root / ".git").exists())
        self.rule("changed result")
        self.assertIn("orders:R1", self.hook())

    def test_enabled_new_project_does_not_borrow_a_parent_repository_head(self) -> None:
        subprocess.run(["git", "init", "-q", str(self.root.parent)], check=True)
        subprocess.run(
            [
                "git",
                "-C",
                str(self.root.parent),
                "-c",
                "user.name=Test",
                "-c",
                "user.email=test@example.invalid",
                "commit",
                "--allow-empty",
                "-qm",
                "test: parent",
            ],
            check=True,
        )
        self.enable()
        self.rule()
        self.assertIn("orders:R1", self.hook())
        self.assertFalse((self.root / ".git").exists())

    def test_unborn_default_branch_needs_no_python_or_work_branch(self) -> None:
        self.git("init", "-q", "-b", "main")
        self.enable()
        self.rule()
        self.assertIn("orders:R1", self.hook())
        self.assertEqual(self.git("branch", "--show-current").strip(), "main")
        self.assertFalse((self.root / "platform").exists())
        result = subprocess.run(
            ["git", "rev-parse", "--verify", "HEAD"],
            cwd=self.root,
            capture_output=True,
            check=False,
        )
        self.assertNotEqual(result.returncode, 0)

    def test_differently_named_committed_project_uses_existing_git_diff(self) -> None:
        self.git("init", "-q", "-b", "work/first")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.invalid")
        self.enable()
        self.rule()
        self.git("add", ".")
        self.git("commit", "-qm", "test: initial")
        self.assertEqual(self.hook(), "")
        self.rule("new expectation")
        self.assertIn("orders:R1", self.hook())

    def test_checked_rules_survive_separate_index_commits_and_later_events(self) -> None:
        self.git("init", "-q", "-b", "work/first")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.invalid")
        work = self.enable()
        self.rule()
        second = self.root / "docs/architecture/business/task.md"
        second.write_text("| R1 | original |\n")
        self.git("add", ".")
        self.git("commit", "-qm", "test: initial")
        hooks = self.root / ".git/hooks"
        hook = hooks / "commit-msg"
        hook.write_text(
            f'#!/bin/sh\nexec "{sys.executable}" "{PACKAGE}/hooks/next_step.py" commit\n'
        )
        hook.chmod(0o755)
        self.rule("changed")
        second.write_text("| R1 | changed |\n")
        self.assertIn("task:R1", self.hook())
        state = json.loads((work / "scratch/rule-next-step.json").read_text())
        (work / "journal.md").write_text(f"<!-- rule-self-check: {state['notified']} -->")
        self.assertEqual(self.hook(), "")

        events = []
        for name in ("orders.md", "task.md"):
            self.git("add", "docs/architecture/business/" + name)
            result = subprocess.run(
                ["git", "commit", "-m", "test: one checked rule"],
                cwd=self.root,
                text=True,
                capture_output=True,
                check=True,
            )
            events.append(result.stdout + result.stderr)
            events.append(self.hook())
            events.append(self.hook("Stop"))

        self.assertTrue(all("变更规则：" not in event for event in events))

    def test_checked_rules_do_not_cover_a_new_edit_before_receipt_is_consumed(self) -> None:
        work = self.enable()
        self.rule("first change")
        second = self.root / "docs/architecture/business/task.md"
        second.write_text("| R1 | checked change |\n")
        self.hook()
        state = json.loads((work / "scratch/rule-next-step.json").read_text())
        (work / "journal.md").write_text(f"<!-- rule-self-check: {state['notified']} -->")
        self.rule("later change")

        result = self.hook()

        self.assertIn("变更规则：orders:R1。", result)
        self.assertNotIn("task:R1", result)
        self.assertIn('"decision": "block"', self.hook("Stop"))
        self.assertEqual(self.hook("Stop"), "")

    def test_checked_rule_does_not_cover_an_unchecked_rule(self) -> None:
        work = self.enable()
        self.rule()
        self.hook()
        state = json.loads((work / "scratch/rule-next-step.json").read_text())
        (work / "journal.md").write_text(f"<!-- rule-self-check: {state['notified']} -->")
        self.hook()
        second = self.root / "docs/architecture/business/task.md"
        second.write_text("| R1 | not checked |\n")

        result = self.hook()

        self.assertIn("变更规则：task:R1。", result)
        self.assertNotIn("orders:R1", result)

    def test_missing_receipt_does_not_reuse_coverage(self) -> None:
        work = self.enable()
        self.rule()
        self.hook()
        state = json.loads((work / "scratch/rule-next-step.json").read_text())
        journal = work / "journal.md"
        journal.write_text(f"<!-- rule-self-check: {state['notified']} -->")
        self.hook()
        journal.unlink()
        self.assertIn("orders:R1", self.hook())
        self.assertIn('"decision": "block"', self.hook("Stop"))

    def test_another_item_does_not_reuse_coverage(self) -> None:
        work = self.enable()
        self.rule()
        self.hook()
        state = json.loads((work / "scratch/rule-next-step.json").read_text())
        (work / "journal.md").write_text(f"<!-- rule-self-check: {state['notified']} -->")
        self.hook()
        # 旧工作项停下后唯一 active 是另一项，不复用上一项缓存。
        (work / "brief.md").write_text("---\nstatus: paused\n---\n")
        self.enable("second")
        self.assertIn("orders:R1", self.hook())

    def test_multiple_active_items_are_not_guessed_or_written(self) -> None:
        first, second = self.enable(), self.enable("second")
        self.rule()
        self.assertEqual(self.hook(diagnostic="未能唯一定位当前工作记录"), "")
        self.assertEqual(
            self.hook("SessionStart", diagnostic="未能唯一定位当前工作记录", source="compact"), ""
        )
        self.assertFalse((first / "scratch").exists())
        self.assertFalse((second / "scratch").exists())

    def test_explicit_branch_disambiguates_existing_work(self) -> None:
        self.git("init", "-q", "-b", "work/second")
        first, second = self.enable(), self.enable("second")
        self.rule()
        self.assertIn("orders:R1", self.hook())
        self.assertFalse((first / "scratch").exists())
        self.assertTrue((second / "scratch/rule-next-step.json").exists())

    def test_no_active_item_is_quiet_without_writing(self) -> None:
        work = self.enable()
        (work / "brief.md").write_text("---\nstatus: paused\n---\n")
        self.rule()
        self.assertEqual(self.hook(diagnostic="未能唯一定位当前工作记录"), "")
        self.assertFalse((work / "scratch").exists())

    def test_unenabled_nested_git_does_not_inherit_parent_marker(self) -> None:
        self.enable()
        child = self.root / "nested"
        child.mkdir()
        subprocess.run(["git", "init", "-q", str(child)], check=True)
        self.assertEqual(self.hook("SessionStart", source="compact", cwd=str(child)), "")

    def test_compact_each_time_returns_one_short_notice_without_changing_receipt(self) -> None:
        work = self.enable()
        self.rule()
        self.hook()
        state = work / "scratch/rule-next-step.json"
        before = state.read_bytes()
        (work / "journal.md").write_text("UNTRUSTED_PROJECT_CONTENT")
        for _ in range(2):
            result = json.loads(self.hook("SessionStart", source="compact"))
            output = result["hookSpecificOutput"]
            self.assertEqual(output["hookEventName"], "SessionStart")
            self.assertEqual(output["additionalContext"].count("压缩后接续"), 1)
            self.assertNotIn("UNTRUSTED_PROJECT_CONTENT", output["additionalContext"])
            self.assertNotIn("decision", result)
            self.assertEqual(state.read_bytes(), before)

    def test_other_session_start_sources_are_silent(self) -> None:
        work = self.enable()
        for source in ["resume", "clear", "fork", None]:
            with self.subTest(source=source):
                self.assertEqual(self.hook("SessionStart", source=source), "")
        self.assertFalse((work / "scratch").exists())

    def test_source_package_alone_rebuilds_both_native_exports(self) -> None:
        source = Path(self.temporary.name) / "standalone source"
        shutil.copytree(PACKAGE, source, ignore=shutil.ignore_patterns("__pycache__"))
        self.enable()
        for client in ("claude", "codex"):
            with self.subTest(client=client):
                destination = Path(self.temporary.name) / client
                subprocess.run(
                    [sys.executable, str(source / "export.py"), client, str(destination)],
                    cwd=self.root,
                    check=True,
                    capture_output=True,
                )
                manifest = json.loads((destination / f".{client}-plugin/plugin.json").read_text())
                config = json.loads((destination / manifest["hooks"]).read_text())
                self.assertEqual(manifest["name"], "ai4se-workflow")
                if client == "codex":
                    self.assertEqual(manifest["skills"], "./skills/")
                for name in ("SKILL.md", "references/project-start.md"):
                    relative = Path("skills/flow-work-item") / name
                    self.assertEqual(
                        (destination / relative).read_bytes(), (PACKAGE / relative).read_bytes()
                    )
                self.assertFalse((destination / "hooks.json").exists())
                self.assertTrue((destination / "docs/guide.md").is_file())
                groups = {group["matcher"]: group for group in config["hooks"]["SessionStart"]}
                self.assertEqual(set(groups), {"^startup$", "^compact$"})
                env = {
                    **os.environ,
                    "PLUGIN_ROOT": str(destination),
                    "CLAUDE_PLUGIN_ROOT": str(destination),
                }
                for matcher, session_source, expected in (
                    ("^startup$", "startup", FIRST_TURN_PROMPT),
                    ("^compact$", "compact", "压缩后接续"),
                ):
                    result = subprocess.run(
                        ["bash", "-c", groups[matcher]["hooks"][0]["command"]],
                        env=env,
                        input=json.dumps(
                            {
                                "hook_event_name": "SessionStart",
                                "source": session_source,
                                "cwd": str(self.root),
                                "session_id": "test",
                            }
                        ),
                        text=True,
                        check=True,
                        capture_output=True,
                    )
                    self.assertIn(expected, result.stdout)
                self.assertFalse((self.root / ".claude").exists())
                self.assertFalse((self.root / ".codex").exists())

    def test_codex_source_exports_a_complete_installable_catalog(self) -> None:
        source = Path(self.temporary.name) / "standalone source"
        shutil.copytree(PACKAGE, source, ignore=shutil.ignore_patterns("__pycache__"))
        destination = Path(self.temporary.name) / "new catalog"

        subprocess.run(
            [sys.executable, str(source / "export.py"), "codex-source", str(destination)],
            cwd=self.root,
            check=True,
            capture_output=True,
        )

        catalog = json.loads((destination / ".agents/plugins/marketplace.json").read_text())
        self.assertEqual(catalog["name"], "ai4se-workflow-local")
        self.assertEqual(len(catalog["plugins"]), 1)
        package = destination / catalog["plugins"][0]["source"]["path"]
        manifest = json.loads((package / ".codex-plugin/plugin.json").read_text())
        events = json.loads((package / manifest["hooks"]).read_text())["hooks"]
        self.assertEqual(set(events), {"PostToolUse", "Stop", "SessionStart"})
        self.assertEqual(len(events["SessionStart"]), 2)
        self.assertEqual(len(events["PostToolUse"]), 1)
        self.assertEqual(len(events["Stop"]), 1)
        self.assertEqual(manifest["skills"], "./skills/")
        self.assertEqual(manifest["license"], "MIT")
        self.assertEqual((package / "LICENSE").read_bytes(), (PACKAGE / "LICENSE").read_bytes())
        self.assertEqual(
            (package / "hooks/next_step.py").read_bytes(),
            (PACKAGE / "hooks/next_step.py").read_bytes(),
        )
        self.assertTrue((package / "skills/flow-work-item/references/project-start.md").is_file())
        self.assertFalse((package / "plugin.json").exists())
        self.assertEqual(list(self.root.iterdir()), [])

    def test_codex_source_does_not_overwrite_an_existing_destination(self) -> None:
        destination = Path(self.temporary.name) / "existing catalog"
        destination.mkdir()
        sentinel = destination / "keep.txt"
        sentinel.write_text("keep existing source")

        result = subprocess.run(
            [sys.executable, str(PACKAGE / "export.py"), "codex-source", str(destination)],
            cwd=self.root,
            capture_output=True,
            check=False,
        )

        self.assertEqual(result.returncode, 1)
        self.assertEqual(list(destination.iterdir()), [sentinel])
        self.assertEqual(sentinel.read_text(), "keep existing source")
        self.assertEqual(list(self.root.iterdir()), [])

    def test_packaged_markdown_links_resolve_without_an_author_checkout(self) -> None:
        for document in PACKAGE.rglob("*.md"):
            for link in re.findall(r"\[[^\]\n]+\]\(([^)\n]+)\)", document.read_text()):
                if link.startswith(("https://", "http://", "#")):
                    continue
                target = (document.parent / link.split("#", 1)[0]).resolve()
                self.assertTrue(target.is_relative_to(PACKAGE), (document, link))
                self.assertTrue(target.is_file(), (document, link))

    def test_first_rule_from_packaged_template_produces_a_receipt(self) -> None:
        work = self.enable()
        template = (PACKAGE / "skills/flow-work-item/references/project-start.md").read_text()
        blocks = re.findall(r"```markdown\n(.*?)\n```", template, re.S)
        brief = blocks[0].replace("[日期-主题，与目录名相同]", "first").replace("[域]", "orders")
        (work / "brief.md").write_text(brief)
        rule = blocks[1].replace(
            "[对谁、在什么条件下，允许或必须发生什么]", "待支付订单取消后不能支付"
        )
        directory = self.root / "docs/architecture/business"
        directory.mkdir(parents=True)
        (directory / "orders.md").write_text(rule + "\n")
        self.assertNotIn("| R1 |", brief)
        self.assertIn("orders:R1", self.hook())
        state = json.loads((work / "scratch/rule-next-step.json").read_text())
        (work / "journal.md").write_text(f"<!-- rule-self-check: {state['notified']} -->")
        self.assertEqual(self.hook(), "")


if __name__ == "__main__":
    unittest.main()
