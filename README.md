# AI Collaboration Workflow Plugins

本仓库是插件索引，每个顶层目录对应一个插件，按完整包放置。

| 插件 | 版本 | 用途 | 入口 |
| --- | --- | --- | --- |
| AI4SE Workflow Plugin | 0.4.0-rc.2 · 团队试用 | 从业务建模到四视图设计、实施验证与工作接续的方法和轻量提醒 | [插件说明](ai4se-workflow/README.md) · [快速开始](ai4se-workflow/README.md#快速开始) · [工程指南](ai4se-workflow/docs/guide.md) |

## 包内容

`ai4se-workflow/` 是完整插件包，包含 28 个技能与事件钩子：

- 工作入口：`flow-work-item`，按问题读取其他技能与相对参考。
- 主线流程：`flow-plan`、`flow-research`、`flow-implement`、`flow-ship`。
- 四视图与界面：`arch-business`、`arch-application`、`arch-data`、`arch-technology`、`arch-ui`，以及 `arch-platform`、`arch-deck`。
- Agent 设计：`agent-eval`、`agent-instructions`、`agent-prompt-design`、`agent-skill-authoring`、`agent-tool-design`。
- 实现：`build-contract`、`build-edge`、`build-migration`、`build-python-module`、`build-web`。
- 验证与评审：`qa-acceptance`、`qa-diagnose`、`qa-regression`、`qa-review`、`qa-ux`、`qa-verify`。

事件钩子定义在 `hooks.json` 与 `hooks/next_step.py`：标准根注册 `PostToolUse`、`Stop`、`SessionStart`；Claude 与 Codex 原生导出在 `SessionStart` 上另有 `^startup$` 与 `^compact$` 两个 matcher。技能与钩子的实际情况以 `plugin.json`、`hooks.json` 与导出结果为准。

## 安装与启用

安装、注册、启用与信任的步骤见 [快速开始](ai4se-workflow/README.md#快速开始) 与 [工程指南](ai4se-workflow/docs/guide.md)；Codex 从零安装、停用、卸载与更新见 [工程指南](ai4se-workflow/docs/guide.md#停用卸载与更新)。下面四件事互相独立，需要分别核对：

| 事实 | 核对方式 |
| --- | --- |
| 安装与发现 | 客户端列出本包与目标版本，例如 `codex plugin list --json` 中的 `installed` 与版本 |
| 启用 | `/plugins` 或客户端插件管理中目标包已启用 |
| 钩子信任 | 本人在客户端 `/hooks` 审阅来源与命令后决定信任；未信任时钩子不执行 |
| 模型实际读取正文 | 会话中确实读到 AI 读取 `flow-work-item` 正文与其方法入口，而非只出现技能名 |

安装入口不会替使用者登录，也不授信或改全局配置；只把技能加入会话不会安装钩子。已有旧包或同名项目入口时先停用旧入口，避免双重注册。环境前提是 Linux/WSL 与 Python 3.12+，已有 Git 项目还需 Git。

## 首轮入口

插件已启用且钩子已受信任时，新会话开头由 `SessionStart` 注入一句固定提示：先读取 `flow-work-item` 正文及其方法入口，按其中路由与用户授权推进，用户只要求讨论时不写文件。该提示不读也不写项目文件，出现一次即结束，不依赖项目启用标记。

仅靠 Codex 0.176+ 默认省略技能描述时，语言触发不足以保证 AI 读取方法；可在宿主允许时按 [工程指南](ai4se-workflow/docs/guide.md) 配置，或审阅并信任钩子。未受信任或插件停用时没有该提示，可直接把 `ai4se-workflow/skills/flow-work-item/SKILL.md` 的路径交给 AI。目标项目已有自己的约定时以项目约定为准；空项目直接使用包内通用方法。

## 已验证

- 包内 44 项 unittest 通过（公开仓库内可直接复现）；候选源仓库上的 90 项关联 pytest、`docs`、`agents`、`messages` 检查与 ruff、mypy 通过。
- 符合 Agent Plugins 1.1.0 schema；`export.py` 的 claude、codex、codex-source 三路导出成功，资源文件一致（`hooks/hooks.json` 仅客户端插件根变量不同），且都携带 `LICENSE`。
- Claude Code 2.1.354 在隔离 HOME 下 `claude plugin validate` 退出 0，列出 28 个技能与 4 条钩子注册；保留 author、icon 与 README 安装提示三条非阻断提示。
- Codex 0.180.0 在隔离环境完成本地来源注册、插件安装、启停与发现（`installed=true`、`enabled=true`）。
- 隔离 Codex 0.180.0 + deepseek-flash high 的两份自然语言样本（无 Git 空目录、刚初始化且尚未提交的空仓库各一次；调用方以 `--dangerously-bypass-hook-trust` 一次性绕过，非持久授信）：`SessionStart` 首轮提示送达，模型读取 `flow-work-item` 与方法文档，首轮零写入，授权后按包内结构写设计；未信任钩子与停用插件的对照中没有提示、未读取技能。

## 未验证与限制

- 真实客户端 `/hooks` 审阅后的持久信任流程与 TUI `/compact` 回调未模拟。
- Claude 侧的自然语言流程未测，只核对了导出、清单与 validate。
- 自然语言样本每个场景只有一次，且使用非默认模型 deepseek-flash high，不能代表其他模型或统计稳定性。
- 首轮入口依赖插件已启用且钩子被信任；两者任一不满足都没有提示。
- 未运行完整 `just ci-changed` 与产品端全量测试。
- 不宣称已在所有客户端、所有模型上稳定，也不宣称开箱即用。

## 许可

本仓库与插件包采用 MIT 许可证，见根 [LICENSE](LICENSE) 与 [ai4se-workflow/LICENSE](ai4se-workflow/LICENSE)（Copyright (c) 2026 abbish）。

[视觉走查](ai4se-workflow/docs/design/visual-audit.md) 改编自 [unslop](https://github.com/heydamir/unslop)（Damir Sokolovsky），按 CC BY 4.0 授权并保留原署名与适用说明；该文的 CC BY 4.0 许可与插件 MIT 许可分别适用。
