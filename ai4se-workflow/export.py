#!/usr/bin/env python3
"""从唯一标准包生成原生目录或新项目 Claude 配置；不安装、不授予信任。"""

import argparse
import json
import logging
import shutil
import sys
from pathlib import Path

ROOT = Path.cwd()
PACKAGE = Path(__file__).resolve().parent
NAME = "ai4se-workflow"
LEGACY_NAME = "ai4se-rule-next-step"


def hooks(command: str) -> dict[str, object]:
    events: dict[str, object] = {
        event: [{"hooks": [{"type": "command", "command": command, "timeout": 5}]}]
        for event in ("PostToolUse", "Stop")
    }
    events["SessionStart"] = [
        {
            "matcher": "^compact$",
            "hooks": [{"type": "command", "command": command, "timeout": 5}],
        }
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
    # 新目录独占创建；不覆盖用户文件，不包含标准 hooks.json，避免双重发现。
    destination.mkdir(parents=True, exist_ok=False)
    (destination / "hooks").mkdir()
    shutil.copy2(PACKAGE / "hooks/next_step.py", destination / "hooks/next_step.py")
    shutil.copy2(PACKAGE / "README.md", destination / "README.md")
    for name in ("docs", "skills"):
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
                    "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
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
    except OSError:
        logging.exception("agent-plugin: 保留现有配置；生成失败，请按工程指南检查路径与权限")
        sys.exit(1)
