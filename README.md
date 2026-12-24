# AI Collaboration Workflow Plugins

本仓库是插件索引，每个顶层目录对应一个插件。

| 插件 | 版本 | 用途 | 安装入口 |
| --- | --- | --- | --- |
| AI4SE Workflow Plugin | 0.3.0-rc.5 · 团队试用 | 工作项接续、业务规则自检与压缩后恢复提醒 | [快速开始](ai4se-workflow/README.md#快速开始) · [工程指南](ai4se-workflow/docs/guide.md) |

取得 `https://github.com/abbish/aicollab-workflow-plugins` 的源码后，进入 `ai4se-workflow/`，按快速开始的三步生成本地来源、注册并安装。环境前提是 Linux/WSL、Python 3.12+；Codex 安装已在 CLI 0.180.0 核对，已有 Git 项目还需 Git。Claude 的同源导出和加载入口见快速开始。使用时在自己的项目或空目录开新会话，并按说明让 AI 读取技能正文。

完整插件包含一个工作入口技能和事件钩子；只加入技能不会安装钩子。安装、登录、启用和钩子信任分别核对：本地安装不需要借用任何人的登录材料，使用模型时本人正常登录，钩子由本人审阅后决定是否信任。旧插件、项目级同名入口与新插件避免混装。

只停用一个项目时移除该项目的 `.agents/ai4se-workflow.enabled`；技能仍可阅读。完整卸载与更新命令见[停用、卸载与更新](ai4se-workflow/docs/guide.md#停用卸载与更新)，会影响当前客户端用户下使用同一插件的其他会话。

已验证：30 项便携测试、17 类记录路径场景的两版脚本对照、Claude/Codex 两端独立导出，以及无登录、断网环境中的 Codex 三步安装、从 rc.4 卸载重装升级、重复目录保护、一个插件技能和三个同源事件钩子的实际发现及卸载；钩子保持未授信。安装后的 `codex plugin list --json` 可核对版本、`installed` 和 `enabled`。

未验证：本轮未调用模型，不能据此认定 AI 实际读取技能、零准备自然语言启动、跨会话完整实施或真实压缩事件送达。阶段推进由 AI 按技能落实，钩子只作提醒。压缩接续依赖原生 `SessionStart` 的 `compact` 事件及已有工作记录，标准根格式不提供压缩提醒；详见[压缩后接续](ai4se-workflow/docs/guide.md#压缩后接续)。其他系统与客户端版本需另行验证。

本版支持沿用项目已有的 `docs/work/<id>/brief.md` 与 `journal.md`，不复制到 `.agents/work`。自动提醒仍需 `.agents/ai4se-workflow.enabled` 标记；无法创建标记或无法唯一定位记录时直接阅读原记录接续，不改权限。提醒脚本已变化，升级后应重新审阅脚本、来源及客户端信任状态，不能沿用旧版本已信任的结论。

升级 AI4SE Workflow Plugin 后，如果旧版缓存已清空，或已写入的自检回执尚未被旧版读取，可能对当前变更补提醒一次。按当前变更核对并记录即可。
