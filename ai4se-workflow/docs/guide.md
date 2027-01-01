# 工程指南

本指南面向 AI4SE Workflow 的使用者，说明安装后的核对、自动提醒的规则、命令行工具、更新、迁移与故障排查。安装命令见 [README](../README.md#快速开始)。

- [安装与核对](#安装与核对)
- [在项目中使用](#在项目中使用)
- [自动提醒](#自动提醒)
- [命令行工具](#命令行工具)
- [更新、停用与卸载](#更新停用与卸载)
- [从旧版本迁移](#从旧版本迁移)
- [故障排查](#故障排查)

## 安装与核对

安装后新建会话，核对以下几项：

| 核对什么 | Claude Code | Codex |
| -------- | ----------- | ----- |
| 版本与启用状态 | `claude plugin list` | `codex plugin list --marketplace aicollab` |
| 三个钩子 | 会话中的 `/hooks` | 会话中的 `/hooks`，并确认已信任 |
| 技能 | 输入 `/ai4se-workflow:` 查看 | CLI 输入 `$` 或运行 `/skills`；ChatGPT 桌面应用输入 `@` |

看到技能只说明插件已安装。要确认 AI 真正使用了工作流，可以看它是否读取了 `discuss-design-or-build-software-features-and-systems` 的正文，以及建议是否针对你的问题。

### 审阅与信任钩子

Codex CLI 首次启动时先询问是否信任当前目录，再提示「Hooks need review」。选择「Review hooks」可以逐项查看来源与命令，确认来自本插件后按 `t` 信任；选择「Continue without trusting」时，三个钩子都不运行。更新插件后需要重新审阅，在此之前钩子不运行。

ChatGPT 桌面应用中的 Codex 不会弹出审阅提示。请点击输入框处的「Review hooks」，或打开 Settings > Hooks，查看来自本插件的三个钩子并决定是否信任。

不信任钩子时：

- 技能仍然可用，AI 仍可能根据技能名称自动使用工作流，也可以[手动点名](#点名使用技能)；
- 没有会话开始时的引导，上下文压缩后不会自动恢复目标与进度，也没有遗漏提醒。

Claude Code 安装后钩子直接生效，可以用 `/hooks` 查看。

### 点名使用技能

| 客户端 | 方式 |
| ------ | ---- |
| Claude Code | 输入 `/`，选择 `ai4se-workflow:discuss-design-or-build-software-features-and-systems` |
| Codex CLI | 输入 `$` 或运行 `/skills`，选择 `ai4se-workflow:discuss-design-or-build-software-features-and-systems` |
| ChatGPT 桌面应用中的 Codex | 输入 `@`，选择「讨论、设计与开发软件」或本插件；输入 `/` 时不显示技能 |

从 0.176 起，Codex 默认只向模型提供技能的名称与路径，由模型按名称选择。为了让业务需求先进入入口技能，17 个由入口转到的技能（`agents/openai.yaml` 中的 `allow_implicit_invocation` 为 `false`）不参与自动选择，但可以点名使用，入口也会按需读取它们。

### 安装范围

插件默认为当前用户安装，在该用户的所有项目中生效。Claude Code 可以只为一个项目安装：在安装命令后加 `--scope project` 或 `--scope local`，更新、停用与卸载时使用相同的 `--scope`。

### 从本地目录安装

无法访问 GitHub 时，可以在其他机器下载本仓库，再用本地路径代替 `marketplace add` 命令中的仓库名，其余步骤不变。安装后请保留该目录。

## 在项目中使用

不需要在项目中做任何初始化。插件不会初始化 Git 仓库，也不需要启用标记。

- **新项目**：确认实施后，AI 在 `docs/work/<日期>-<主题>/` 建立工作记录，在 `docs/architecture/` 编写设计文档。
- **已有项目**：项目自己的文档结构、规范与决定优先。项目已经使用 `.agents/work/` 存放工作记录时，沿用该位置。
- **项目中已有同名技能**：只保留一处，避免 AI 读到两份不同的内容。

工作记录的字段见[工作记录](design/work-items.md)，流程的默认约定见[通用工作流默认](design/workflow.md)。

## 自动提醒

### 触发条件

| 时机 | 条件 | 提醒内容 |
| ---- | ---- | -------- |
| 会话开始、上下文压缩后 | 每次 | 工作流入口；有进行中的工作项时，附上目标、正在做的步骤、未通过的验收、待回答的问题与下一步 |
| 修改代码后 | 本次会话用过本插件的技能，但项目中没有工作项 | 小改动和缺陷修复可以继续；新系统和新功能先建立 `work.json` |
| 修改代码后 | 编写代码之前的步骤还没有产出 | 缺少哪些步骤，分别使用哪个技能；不需要的步骤标为 `skipped` 并写明理由 |
| 修改代码后 | 业务或界面设计正在等待用户同意 | 暂停受影响的部分 |
| 结束一轮回复前 | 修改文件后没有更新 `work.json` | 核对步骤、验收与下一步 |
| 结束一轮回复前 | `work.json` 的结构不正确 | 哪个字段有误，应当是什么 |
| 结束一轮回复前 | 工作项处于交付阶段 | 哪些验收通过后又修改过代码；哪些设计改动没有完成、在文档中找不到，或没有对应的验收 |
| 结束一轮回复前 | 工作项已经合入 | 哪些已通过的验收没有记录提交号 |
| 结束一轮回复前 | 工作项标为已完成 | 还有哪些事项没有了结 |

恢复会话（resume）和派生会话（fork）保留了原有上下文，不重复会话引导。

### 提醒的规则

- 同一问题只提醒一次；情况变化后可以再提醒一次。没有工作项的提醒每个会话最多一次。
- 结束前的提醒会让 AI 多处理一轮，这一轮结束时不再检查，因此不会形成循环。
- 本次会话没有修改过文件时，不出现修改后和结束前的提醒。
- 钩子出错时只输出日志，不影响当前操作。

### 如何判断

- **当前工作项**：优先取分支名中某一段与工作项 id 相同的，例如 `feat/2026-01-15-order-refund`；其次取本次会话修改过的；在 `main`、`master` 分支或没有 Git 时，取唯一进行中的。无法确定时不提醒。
- **修改了什么**：修改时间晚于会话开始的代码与文档。在 Git 仓库中只看未提交的文件。依赖目录、构建产物和被 Git 忽略的文件不计入。
- **步骤是否完成**：`work.json` 中该步骤的状态为 `done`，且列出的产出文件存在。
- **验收是否过期**：验收记录的提交之后，当前分支又修改过代码。从其他分支合并进来的改动不计入。

钩子不判断内容的质量。没有收到提醒，不代表设计、测试或验收已经合格。

### 已知边界

以下情况可能多提醒：

- 会话期间由其他程序修改、尚未提交的文件，会被当作本次修改。

以下情况不会提醒：

- 在功能分支上，分支名中没有与工作项 id 相同的一段，且本次会话没有修改过该工作项的 `work.json`；
- 设计、代码与完整的 `work.json` 由同一条命令写入；
- 文件由同一条命令写入并提交，或先提交再结束，此时不提示 `work.json` 没有更新；
- 只修改了配置文件，或使用不常见后缀的源码；
- 合并、变基或拣选尚未完成；
- 工作记录仍是旧的 `brief.md` 格式。

### 关闭提醒

- **Claude Code**：在项目目录运行 `claude plugin disable ai4se-workflow@aicollab --scope local`，只在该项目停用插件。
- **Codex**：按[更新、停用与卸载](#更新停用与卸载)停用插件，影响当前用户的所有项目。

## 命令行工具

在项目目录中运行：

```sh
python3 <安装目录>/hooks/work.py <命令>
```

查看安装目录：Claude Code 运行 `claude plugin list --json`，取本插件的 `installPath`；Codex 在运行 `codex plugin add` 时显示，默认位于 `~/.codex/plugins/cache/aicollab/ai4se-workflow/<版本>`。

| 命令 | 说明 |
| ---- | ---- |
| `check [id]` | 列出结构错误与结束前需要处理的事项。有事项时退出码为 1 |
| `resume [id]` | 列出目标、正在做的步骤、未通过的验收、待回答的问题与下一步 |
| `pr [id]` | 输出 PR 描述，包括由 AI 决定的事项、设计影响、验证结果与风险 |
| `record [id]` | 输出工作记录。工作项完成或放弃后，同时写入该工作项目录的 `record.md` |
| `show <业务域>` | 汇总 `docs/` 下该业务域的文档 |
| `audit <起始日期> <截止日期>` | 汇总这段时间内有进展的工作项。日期格式为 `2026-01-15`；加 `--json` 输出完整数据 |

省略 `id` 时，按分支名确定工作项；在 `main`、`master` 分支或没有 Git 时，取唯一进行中的。无法确定时需要写明 `id`。

### show 的统计口径

- **规则**：「业务规则」表中的编号。
- **验收用例标注**：需要 Git 仓库。统计 `acceptance` 目录下 Python 用例中的 `rules("业务域", "R1")` 标注，同一规则只计一次。没有标注不等于没有测试。
- **由 AI 决定的事项**：「决定」表中标明「代定」且没有记录用户确认的行。
- **待确认**：「待确认」一节的条目。
- **缺口**：进行中的工作项登记的缺口，以及 `docs/architecture/feature-map.toml` 中的缺口。后者需要 Python 3.11 或更高版本。

无法读取的部分会注明没有读取，不计为 0。

### audit 的统计口径

- 需要 Git 仓库。经过只来自提交历史，未提交的变化不在内。
- PR 只统计带有 GitHub 标准合并信息（`Merge pull request #…`）的，其他方式合入的不在内。
- 状态与异常以运行时的记录为准，不是截止日期当天的状态。
- 列出五种异常：完成后重新打开、没有评审就合入、评审与编写使用同一个模型、`critical` 级别的工作没有批准记录、验收已过期。验收是否过期只检查当前分支上进行中的工作项。
- 旧的 `brief.md` 格式只读取标题、级别与状态，不计为异常。

## 更新、停用与卸载

### 更新

```sh
# Claude Code
claude plugin marketplace update aicollab
claude plugin update ai4se-workflow@aicollab

# Codex
codex plugin marketplace upgrade aicollab
codex plugin add ai4se-workflow@aicollab
```

更新后新建会话。Codex 需要重新审阅钩子。

从本地目录安装时，Codex 不支持 `marketplace upgrade`：请先卸载插件并移除插件集，再从新目录安装。

### 停用

- **Claude Code**：`claude plugin disable ai4se-workflow@aicollab`，恢复时把 `disable` 换成 `enable`。
- **Codex**：在 `~/.codex/config.toml` 中，将 `[plugins."ai4se-workflow@aicollab"]` 的 `enabled` 改为 `false`。

### 卸载

```sh
# Claude Code
claude plugin uninstall ai4se-workflow@aicollab
claude plugin marketplace remove aicollab

# Codex
codex plugin remove ai4se-workflow@aicollab
codex plugin marketplace remove aicollab
```

卸载不会删除项目中的工作记录与设计文档。提醒标记保存在 `~/.local/state/ai4se-workflow/`，可以自行删除。

## 从旧版本迁移

0.4.0-rc.14 及更早版本使用的插件集名称是 `ai4se`，从 0.4.0-rc.15 起改为 `aicollab`。请先移除旧的插件和插件集：

```sh
# Claude Code
claude plugin uninstall ai4se-workflow@ai4se
claude plugin marketplace remove ai4se

# Codex
codex plugin remove ai4se-workflow@ai4se
codex plugin marketplace remove ai4se
```

只添加过插件集、没有安装插件时，跳过每组的第一条命令。然后按 [README](../README.md#快速开始) 重新安装，并新建会话。

- 更早从本地目录安装的版本，插件集名称可能是 `ai4se-workflow-local`，请在上述命令中替换 `ai4se`。
- 从 0.4.0-rc.17 起，入口技能 `flow-work-item` 改名为 `discuss-design-or-build-software-features-and-systems`。在自己的文档、提示词或脚本中引用过旧名称的，请一并修改。
- 从 0.4.0-rc.20 起，`build-python-module` 改名为 `build-backend-module`，`arch-deck` 不再提供。引用过这两个名称的，请一并修改。
- 从 0.4.0-rc.21 起，工作记录多一步 `scope`（这次做到哪由你定）。已有的记录仍可使用；还在进行的，补上你定范围时的原话，或标为 `skipped` 并写明原因。
- 项目中已有的文档不受影响。旧的 `brief.md` 工作记录仍可阅读，但不触发提醒；新的工作使用 `work.json`。

## 故障排查

**没有会话引导或提醒**

1. 确认插件已启用，并在安装或更新后新建了会话。
2. 在 `/hooks` 中确认三个钩子都存在；Codex 还需要确认已信任。
3. 运行 `check`，确认能找到当前工作项。功能分支的名称中需要有一段与工作项 id 相同。
4. 确认工作项的 `tier`。只有 `feature` 与 `critical` 要求先完成设计。
5. 同一问题可能已经提醒过，不会重复。

可以在项目目录中手动运行钩子，查看输出与日志：

```sh
echo '{"hook_event_name":"Stop","cwd":"'"$PWD"'","session_id":"manual"}' | python3 <安装目录>/hooks/next_step.py native
```

没有输出表示没有需要提醒的内容。

**AI 没有按工作流进行**

按[点名使用技能](#点名使用技能)选择 `discuss-design-or-build-software-features-and-systems`，或把 `<安装目录>/skills/discuss-design-or-build-software-features-and-systems/SKILL.md` 的路径告诉它。

**`codex plugin list` 长时间没有返回**

该命令可能正在通过 Git 获取其他远端插件集，网络或代理不通时会一直等待。加上 `--marketplace aicollab` 可以只查看本插件集。
