# AI Collab

面向 Claude Code 与 Codex 的开源插件集，让 AI 按专业的软件工程方法协作：先理解业务、完成设计，再进入开发、测试与交付。

[![Version](https://img.shields.io/github/v/tag/abbish/aicollab-workflow-plugins?include_prereleases&sort=semver&label=version)](https://github.com/abbish/aicollab-workflow-plugins/tags)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

> **预览版**：核心流程已可使用，工作记录的格式和命令在 1.0 之前仍可能调整，变更见[更新日志](CHANGELOG.md)。

## 插件

| 插件 | 用途 | 支持的客户端 |
| ---- | ---- | ------------ |
| [AI4SE Workflow](ai4se-workflow/README.md) | 从一句业务需求出发，引导 AI 完成业务建模、架构设计、实现、验证与交付 | Claude Code、Codex |

## 为什么需要它

AI 编程助手写代码很快，但常常在业务还没理清时就开始实现，之后反复返工；对话一长，前面确认过的规则和决定也容易丢失。

AI4SE Workflow 针对这两个问题：

- **设计先行**：由业务建模主导设计，理清角色、对象、状态与规则后，再推导应用、数据、技术与界面方案。
- **范围由你定**：AI 摆出从头到尾的步骤和取舍，做哪些、不做哪些由你决定，不会自行缩成一个小版本。
- **主动引导**：你只需要描述业务问题。AI 会给出建议和选项，就关键决定向你确认，不要求你熟悉流程或准备模板。
- **全程可追溯**：业务规则使用固定编号，设计与测试引用同一编号；目标、决定和验收结果保存在项目里，更换会话后可以继续。
- **轻量提醒**：遗漏步骤时提醒 AI 自查，同一问题只提醒一次，不阻断操作。

## 快速开始

### 环境要求

- Claude Code 或 Codex
- Python 3.9 或更高版本
- Git（推荐）

### 安装

**Claude Code**

```sh
claude plugin marketplace add abbish/aicollab-workflow-plugins
claude plugin install ai4se-workflow@aicollab
```

**Codex**

```sh
codex plugin marketplace add abbish/aicollab-workflow-plugins
codex plugin add ai4se-workflow@aicollab
```

`aicollab` 是本插件集的名称，只需添加一次，其中的插件分别安装。

安装后请新建会话。Codex 需要你审阅并信任插件的三个钩子，会话引导和遗漏提醒才会生效：Codex CLI 首次启动时会提示；ChatGPT 桌面应用请点击输入框处的「Review hooks」，或打开 Settings > Hooks。不信任钩子时，技能仍然可用。

### 开始使用

在项目目录或空目录中，直接描述你要解决的问题：

> 我想做一个几个人共用的会议室预约，现在总撞时间

AI 会一次谈一处：给出建议，问一个问题，等你回答后再谈下一处。谈定后告诉它做出来，它会继续完成设计、开发与验证。

AI 没有自动使用工作流时，可以点名入口技能 `discuss-design-or-build-software-features-and-systems`：Claude Code 输入 `/`，Codex CLI 输入 `$` 或运行 `/skills`，ChatGPT 桌面应用输入 `@`。

完整的使用说明见 [AI4SE Workflow 文档](ai4se-workflow/README.md)。

## 更新与卸载

| 操作 | Claude Code | Codex |
| ---- | ----------- | ----- |
| 更新插件集 | `claude plugin marketplace update aicollab` | `codex plugin marketplace upgrade aicollab` |
| 更新插件 | `claude plugin update ai4se-workflow@aicollab` | `codex plugin add ai4se-workflow@aicollab` |
| 卸载插件 | `claude plugin uninstall ai4se-workflow@aicollab` | `codex plugin remove ai4se-workflow@aicollab` |
| 移除插件集 | `claude plugin marketplace remove aicollab` | `codex plugin marketplace remove aicollab` |

更新时先更新插件集，再更新插件，然后新建会话。从 0.4.0-rc.14 或更早版本升级，请参阅[迁移说明](ai4se-workflow/docs/guide.md#从旧版本迁移)。

## 参与贡献

欢迎通过 [Issues](https://github.com/abbish/aicollab-workflow-plugins/issues) 报告问题或提出建议，提交前请阅读[贡献指南](CONTRIBUTING.md)。

## 许可证

本项目基于 [MIT 许可证](LICENSE)发布。其中[视觉走查方法](ai4se-workflow/docs/design/visual-audit.md)改编自 Damir Sokolovsky 的 [unslop](https://github.com/heydamir/unslop)，遵循 CC BY 4.0。
