#!/usr/bin/env python3
"""从唯一标准包生成原生目录或新项目 Claude 配置；不安装、不授予信任。"""

import argparse
import json
import logging
import re
import shutil
import sys
from collections.abc import Iterator
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path.cwd()
PACKAGE = Path(__file__).resolve().parent
NAME = "ai4se-workflow"
LEGACY_NAME = "ai4se-rule-next-step"


def validate_resources() -> None:
    """只检查随包资源闭合，不判断业务设计或模型是否使用了技能。"""
    for path in sorted(PACKAGE.rglob("*")):
        if path.is_symlink():
            raise ValueError(f"{path.relative_to(PACKAGE)}: package resources must not be symlinks")
        if not path.is_file() or path.suffix != ".md":
            continue
        content = path.read_text()
        _validate_skill_front_matter(path, content)
        _validate_links(path, content)
        _validate_section_references(path, content)


def _validate_skill_front_matter(path: Path, content: str) -> None:
    if path.name != "SKILL.md":
        return
    expected = f"name: {path.parent.name}"
    if not content.startswith("---\n") or expected not in content.split("---", 2)[1].splitlines():
        raise ValueError(f"{path.relative_to(PACKAGE)}: expected frontmatter {expected}")


def _relative_target(path: Path, link: str) -> tuple[str, Path] | None:
    parsed = urlsplit(link)
    if parsed.scheme or parsed.netloc or not parsed.path:
        return None
    target = (path.parent / unquote(parsed.path)).resolve()
    if not target.is_relative_to(PACKAGE.resolve()):
        raise ValueError(f"{path.relative_to(PACKAGE)}: package resource escapes package {link}")
    return parsed.fragment, target


def _validate_links(path: Path, content: str) -> None:
    for number, link in markdown_links(content):
        resolved = _relative_target(path, link)
        if resolved is None:
            continue
        fragment, target = resolved
        if not target.exists():
            label = path.relative_to(PACKAGE)
            raise ValueError(f"{label}:{number}: missing package resource {link}")
        if (
            fragment
            and target.is_file()
            and target.suffix == ".md"
            and unquote(fragment).lower() not in headings(target.read_text())
        ):
            label = path.relative_to(PACKAGE)
            raise ValueError(f"{label}:{number}: missing package anchor {link}")


def _validate_section_references(path: Path, content: str) -> None:
    own_sections = section_names(content)
    for number, section in same_page_section_references(content):
        if section not in own_sections:
            label = path.relative_to(PACKAGE)
            raise ValueError(f"{label}:{number}: missing same-page section 「{section}」")
    for number, link, section in section_references(content):
        resolved = _relative_target(path, link)
        if resolved is None or not resolved[1].is_file():
            continue
        if section not in section_names(resolved[1].read_text()):
            label = path.relative_to(PACKAGE)
            raise ValueError(f"{label}:{number}: missing package section {link}「{section}」")


def markdown_links(content: str) -> Iterator[tuple[int, str]]:
    # 简化：包内只使用内联 Markdown 链接；新增其他链接写法时扩展此构建校验。
    fence = ""
    for number, line in enumerate(content.splitlines(), 1):
        mark = re.match(r"^\s*(`{3,}|~{3,})", line)
        if mark:
            token = mark.group(1)
            if not fence:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence):
                fence = ""
            continue
        if not fence:
            for link in re.findall(r"\[[^\]]*\]\(([^)\s]+)\)", line):
                yield number, link


def section_names(content: str) -> set[str]:
    return {line.lstrip("#").strip() for line in content.splitlines() if line.startswith("#")}


def headings(content: str) -> set[str]:
    names: set[str] = set()
    for name in section_names(content):
        anchor = re.sub(r"[^\w\u4e00-\u9fff -]", "", name.lower()).replace(" ", "-")
        names.add(anchor)
    return names


def section_references(content: str) -> Iterator[tuple[int, str, str]]:
    # 简化：章节引用写成 [文字](包内相对链接) 后可隔少量说明（如「的」、括注）再写「章节标题」；
    # 新增其他写法时扩展此校验。
    fence = ""
    for number, line in enumerate(content.splitlines(), 1):
        mark = re.match(r"^\s*(`{3,}|~{3,})", line)
        if mark:
            token = mark.group(1)
            if not fence:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence):
                fence = ""
            continue
        if fence:
            continue
        for match in re.finditer(
            r"\[[^\]]*\]\(([^)\s]+)\)([^\n\[\]。；、，「]{0,24}?)「([^」\n]+)」", line
        ):
            yield number, match.group(1), match.group(3)


def same_page_section_references(content: str) -> Iterator[tuple[int, str]]:
    # 简化：同文件章节写成本页「标题」，一次可连写多个标题；新增写法时扩展此校验。
    fence = ""
    for number, line in enumerate(content.splitlines(), 1):
        mark = re.match(r"^\s*(`{3,}|~{3,})", line)
        if mark:
            token = mark.group(1)
            if not fence:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence):
                fence = ""
            continue
        if fence:
            continue
        for group in re.findall(r"本页((?:「[^」\n]+」[、，,与和及\s]*)+)", line):
            for section in re.findall(r"「([^」\n]+)」", group):
                yield number, section


def hooks(command: str) -> dict[str, object]:
    events: dict[str, object] = {
        event: [{"hooks": [{"type": "command", "command": command, "timeout": 5}]}]
        for event in ("PostToolUse", "Stop")
    }
    events["SessionStart"] = [
        {
            "matcher": "^startup$",
            "hooks": [{"type": "command", "command": command, "timeout": 5}],
        },
        {
            "matcher": "^compact$",
            "hooks": [{"type": "command", "command": command, "timeout": 5}],
        },
    ]
    return {"hooks": events}


def write(path: Path, data: object) -> None:
    with path.open("x") as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def project_hooks(root: Path, user_settings: Path) -> None:
    local = root / ".claude/settings.local.json"
    sources = (root / ".claude/settings.json", user_settings)
    # 保留任何已有本地配置。已启用同一插件/项目入口也不重复注册。
    if local.exists() or any(
        path.is_file()
        and any(key in path.read_text() for key in (NAME, LEGACY_NAME, "next_step.py"))
        for path in sources
    ):
        sys.stdout.write("业务自检：保留已有配置；入口选择见 包内 docs/guide.md。\n")
        return
    command = (
        'python3 "$CLAUDE_PROJECT_DIR/.agents/plugins/ai4se-workflow/hooks/next_step.py" native'
    )
    local.parent.mkdir(exist_ok=True)
    write(local, hooks(command))
    sys.stdout.write("已生成本项目 Claude hooks；加载与信任由客户端确认，不另装同名插件。\n")


def export(client: str, destination: Path) -> None:
    validate_resources()
    # 新目录独占创建；不覆盖用户文件，不包含标准 hooks.json，避免双重发现。
    destination.mkdir(parents=True, exist_ok=False)
    (destination / "hooks").mkdir()
    shutil.copy2(PACKAGE / "hooks/next_step.py", destination / "hooks/next_step.py")
    shutil.copy2(PACKAGE / "README.md", destination / "README.md")
    shutil.copy2(PACKAGE / "LICENSE", destination / "LICENSE")
    for name in ("docs", "skills", "examples"):
        if (PACKAGE / name).is_dir():
            shutil.copytree(PACKAGE / name, destination / name)
    manifest = json.loads((PACKAGE / "plugin.json").read_text())
    manifest.pop("$schema")
    if client == "codex":
        manifest["interface"] = {"displayName": manifest.pop("displayName")}
        if (PACKAGE / "skills").is_dir():
            manifest["skills"] = "./skills/"
    manifest["hooks"] = "./hooks/hooks.json"
    metadata = destination / f".{client}-plugin"
    metadata.mkdir()
    write(metadata / "plugin.json", manifest)
    variable = "CLAUDE_PLUGIN_ROOT" if client == "claude" else "PLUGIN_ROOT"
    write(
        destination / "hooks/hooks.json",
        hooks(f'python3 "${{{variable}}}/hooks/next_step.py" native'),
    )
    sys.stdout.write(f"已生成 {client} 兼容目录：{destination.resolve()}；未安装、未注册或授信。\n")


def codex_source(destination: Path) -> None:
    """生成独立本地来源；复用原生导出，不调用客户端或接触用户配置。"""
    validate_resources()
    destination.mkdir(parents=True, exist_ok=False)
    export("codex", destination / "plugins" / NAME)
    catalog = destination / ".agents/plugins/marketplace.json"
    catalog.parent.mkdir(parents=True)
    write(
        catalog,
        {
            "name": "ai4se-workflow-local",
            "plugins": [
                {
                    "name": NAME,
                    "source": {"source": "local", "path": "./plugins/" + NAME},
                    "policy": {
                        "installation": "AVAILABLE",
                        "authentication": "ON_INSTALL",
                    },
                    "category": "Productivity",
                }
            ],
        },
    )
    sys.stdout.write(f"已生成独立 Codex 来源：{destination.resolve()}；请按工程指南注册和安装。\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("client", choices=("project", "claude", "codex", "codex-source"))
    parser.add_argument("destination", nargs="?", type=Path)
    args = parser.parse_args()
    if args.client == "project":
        if args.destination is not None:
            parser.error("project uses the current repository; no destination")
        project_hooks(ROOT, Path.home() / ".claude/settings.json")
    elif args.destination is None:
        parser.error("native export requires a new destination directory")
    elif args.client == "codex-source":
        codex_source(args.destination)
    else:
        export(args.client, args.destination)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError):
        logging.exception("agent-plugin: 保留现有配置；生成失败，请按工程指南检查路径与权限")
        sys.exit(1)
