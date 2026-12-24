"""随包方法的构建与读取回归；不证明模型选用或设计效果。"""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[1]


class ResourceTest(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.source = self.root / "standalone"
        shutil.copytree(PACKAGE, self.source, ignore=shutil.ignore_patterns("__pycache__"))

    def export(self, client: str, destination: Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(self.source / "export.py"), client, str(destination)],
            cwd=self.root,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_both_clients_export_all_methods_and_relative_resources(self) -> None:
        expected = sorted((self.source / "skills").glob("*/SKILL.md"))
        self.assertEqual(len(expected), 28)

        for client in ("codex", "claude"):
            with self.subTest(client=client):
                destination = self.root / client
                result = self.export(client, destination)

                self.assertEqual(result.returncode, 0, result.stderr)
                manifest = json.loads((destination / f".{client}-plugin/plugin.json").read_text())
                self.assertEqual(manifest["name"], "ai4se-workflow")
                self.assertEqual(manifest["license"], "MIT")
                self.assertEqual(manifest["hooks"], "./hooks/hooks.json")
                self.assertFalse((destination / "hooks.json").exists())
                self.assertFalse((destination / "plugin.json").exists())
                self.assertEqual(
                    (destination / "LICENSE").read_bytes(),
                    (self.source / "LICENSE").read_bytes(),
                )
                for folder in ("skills", "docs", "examples"):
                    for source in (self.source / folder).rglob("*"):
                        if source.is_file():
                            copied = destination / source.relative_to(self.source)
                            self.assertEqual(copied.read_bytes(), source.read_bytes())

    def test_missing_business_method_rejects_export_before_creation(self) -> None:
        shutil.rmtree(self.source / "skills/arch-business")
        destination = self.root / "broken"

        result = self.export("codex-source", destination)

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("arch-business/SKILL.md", result.stderr)
        self.assertIn("missing package resource", result.stderr)
        self.assertFalse(destination.exists())

    def test_missing_any_core_method_rejects_export(self) -> None:
        required = {
            "docs/design/README.md",
            "docs/design/context.md",
            "docs/design/business.md",
            "docs/design/application.md",
            "docs/design/data.md",
            "docs/design/technology.md",
            "docs/design/workflow.md",
            "docs/design/acceptance.md",
            "docs/design/ui.md",
            "docs/design/interactions.md",
            "docs/design/glossary.md",
        }
        for relative in sorted(required):
            with self.subTest(reference=relative):
                source = self.root / f"standalone-{relative.replace('/', '-')}"
                destination = self.root / f"broken-{relative.replace('/', '-')}"
                shutil.copytree(PACKAGE, source, ignore=shutil.ignore_patterns("__pycache__"))
                (source / relative).unlink()
                result = subprocess.run(
                    [sys.executable, str(source / "export.py"), "codex", str(destination)],
                    cwd=self.root,
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertNotEqual(result.returncode, 0, relative)
                self.assertIn("missing package", result.stderr)
                self.assertFalse(destination.exists())

    def test_missing_method_reference_rejects_export(self) -> None:
        (self.source / "docs/design/business.md").unlink()

        result = self.export("claude", self.root / "broken")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("business.md", result.stderr)
        self.assertFalse((self.root / "broken").exists())

    def test_restored_reference_exports_without_changing_method(self) -> None:
        path = self.source / "docs/design/business.md"
        original = path.read_bytes()
        path.unlink()
        self.assertNotEqual(self.export("codex", self.root / "fixed").returncode, 0)

        path.write_bytes(original)
        result = self.export("codex", self.root / "fixed")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.root / "fixed/docs/design/business.md").read_bytes(), original)

    def test_external_symlink_is_not_a_portable_resource(self) -> None:
        path = self.source / "docs/design/business.md"
        outside = self.root / "outside.md"
        outside.write_bytes(path.read_bytes())
        path.unlink()
        path.symlink_to(outside)

        result = self.export("claude", self.root / "broken")

        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.root / "broken").exists())

    def test_required_method_docs_and_entries_ship(self) -> None:
        expected = {
            "docs/design/README.md": ("设计的分工", "新功能的设计流程", "推导与走查"),
            "docs/design/context.md": ("目标项目缺少约定时的默认", "直接进入专项技能"),
            "docs/design/workflow.md": (
                "代定与人的关卡",
                "可以停下来问人的情况",
                "检查的准入",
                "记录与接续",
            ),
            "docs/design/acceptance.md": (
                "独立性与证据分层",
                "页面路径与命令路径计步",
                "覆盖与结论",
            ),
            "docs/design/ui.md": ("信息架构", "五类页面", "页面模式", "可访问性与国际化"),
            "docs/design/interactions.md": (
                "操作与反馈",
                "视觉与部件",
                "关键操作规格",
                "表单与对话框",
                "部件清单",
                "走查清单",
            ),
            "docs/design/glossary.md": ("每行写什么", "何时维护"),
            "docs/design/visual-audit.md": ("走查",),
        }
        for relative, sections in expected.items():
            with self.subTest(document=relative):
                content = (self.source / relative).read_text()
                for section in sections:
                    self.assertIn(section, content)

        for skill in sorted((self.source / "skills").glob("*/SKILL.md")):
            with self.subTest(skill=skill.parent.name):
                opening = "\n".join(skill.read_text().splitlines()[:32])
                self.assertIn("方法入口：", opening)

    def test_broken_section_reference_rejects_export(self) -> None:
        path = self.source / "docs/design/README.md"
        path.write_text(
            path.read_text().replace("「目标项目缺少约定时的默认」", "「不存在的章节」")
        )

        result = self.export("codex", self.root / "broken")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("missing package section", result.stderr)
        self.assertFalse((self.root / "broken").exists())

    def test_broken_same_page_section_reference_rejects_export(self) -> None:
        path = self.source / "skills/qa-review/SKILL.md"
        original = path.read_text()
        path.write_text(original.replace("「边界」", "「不存在的章节」", 1))

        result = self.export("codex", self.root / "broken")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("missing same-page section", result.stderr)
        self.assertFalse((self.root / "broken").exists())

    def test_broken_link_section_with_intervening_text_rejects_export(self) -> None:
        path = self.source / "docs/design/README.md"
        path.write_text(path.read_text() + "\n[业务建模与文档](business.md) 的「不存在的章节」\n")

        result = self.export("codex", self.root / "broken")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("missing package section", result.stderr)
        self.assertFalse((self.root / "broken").exists())

    def test_broken_anchor_rejects_export(self) -> None:
        path = self.source / "docs/design/README.md"
        path.write_text(path.read_text() + "\n[缺失锚点](context.md#不存在的锚点)\n")

        result = self.export("claude", self.root / "broken")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("missing package anchor", result.stderr)
        self.assertFalse((self.root / "broken").exists())

    def test_bad_skill_identity_cannot_be_exported_as_valid(self) -> None:
        path = self.source / "skills/arch-business/SKILL.md"
        path.write_text(path.read_text().replace("name: arch-business", "name: other"))

        result = self.export("codex", self.root / "broken")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("expected frontmatter name: arch-business", result.stderr)


if __name__ == "__main__":
    unittest.main()
