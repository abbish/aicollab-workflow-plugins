# AI Collab

每个顶层目录是一个插件，目前只有 `ai4se-workflow`（AI4SE Workflow Plugin）。

帮 AI 先把业务和设计想清楚，再实现、验证、交付；漏了步骤时提醒它一次。用于 Codex 与 Claude Code，需要 Python 3.9+。

## 安装

`aicollab` 是这个仓库的来源名，添加一次即可，里面每个插件单独安装。

Codex，在终端里执行：

```sh
codex plugin marketplace add abbish/aicollab-workflow-plugins
codex plugin add ai4se-workflow@aicollab
```

Claude Code，在终端里执行：

```sh
claude plugin marketplace add abbish/aicollab-workflow-plugins
claude plugin install ai4se-workflow@aicollab
```

以前从来源 `ai4se` 或本地目录装过的，先[卸载旧版](https://github.com/abbish/aicollab-workflow-plugins/blob/main/ai4se-workflow/docs/guide.md#停用卸载与更新)。

## 开始用

到要工作的项目或空目录里开新会话。Codex 第一次启动会请你审阅三项钩子（`SessionStart`、`PostToolUse`、`Stop`），看过后决定是否信任；不信任时技能照样能用，只是没有提醒。

然后直接说要做什么，不用提技能名：

> 我想做一个几个人共用的会议室预约，现在总撞时间。先讨论清楚再动手。

## 更新与卸载

更新：

```sh
# Codex
codex plugin marketplace upgrade aicollab
codex plugin add ai4se-workflow@aicollab

# Claude Code
claude plugin marketplace update aicollab
claude plugin update ai4se-workflow@aicollab
```

卸载：

```sh
# Codex
codex plugin remove ai4se-workflow@aicollab
codex plugin marketplace remove aicollab

# Claude Code
claude plugin uninstall ai4se-workflow@aicollab
claude plugin marketplace remove aicollab
```

更新后开新会话生效，Codex 会再请你审阅一次钩子。

## 更多

[提醒什么时候出现、有哪些命令](https://github.com/abbish/aicollab-workflow-plugins/blob/main/ai4se-workflow/README.md) · [工程指南与排障](https://github.com/abbish/aicollab-workflow-plugins/blob/main/ai4se-workflow/docs/guide.md) · [许可](https://github.com/abbish/aicollab-workflow-plugins/blob/main/LICENSE)

[视觉走查](https://github.com/abbish/aicollab-workflow-plugins/blob/main/ai4se-workflow/docs/design/visual-audit.md)改编自 [unslop](https://github.com/heydamir/unslop)（Damir Sokolovsky），按 CC BY 4.0 授权；其余为 MIT。

这里的内容由源码仓库生成，不直接在这里改。
