# AI4SE Workflow

让 AI 按完整的软件工程流程工作：从业务问题出发，依次完成业务建模、架构设计、实现、验证与交付。支持 Claude Code 与 Codex。

- [快速开始](#快速开始)
- [工作方式](#工作方式)
- [技能](#技能)
- [自动提醒](#自动提醒)
- [命令行工具](#命令行工具)
- [安全与隐私](#安全与隐私)
- [兼容性与已知限制](#兼容性与已知限制)
- [文档](#文档)

## 快速开始

需要 Python 3.9 或更高版本，推荐在 Git 仓库中使用。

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

安装后新建会话，直接描述要解决的问题：

> 我想做一个几个人共用的会议室预约，现在总撞时间

AI 会一次谈一处：给出建议，问一个问题，等你回答后再谈下一处。以下节选自一次实际对话：

> 我建议先解决最核心的问题：**大家都能看到会议室什么时候空闲，已经被预约的时间不能重复预约。**
>
> 比如小王约了周三下午 2 点到 3 点，小李再约 2 点半到 3 点半，系统就直接提醒时间冲突。
>
> 想了解一下，你们现在是怎么约会议室的？在微信群里说一声、用共享表格登记，还是直接去会议室看有没有人？

按照工作流，讨论阶段不在项目中创建文件。你确认要做之后，AI 才会建立工作记录并开始推进；小改动和缺陷修复不需要工作记录。

> [!NOTE]
> 在 Codex 中，插件的三个钩子（`SessionStart`、`PostToolUse`、`Stop`）需要你审阅并信任后才会运行。Codex CLI 首次启动时会提示审阅；ChatGPT 桌面应用不会弹出提示，请点击输入框处的「Review hooks」，或打开 Settings > Hooks。不信任钩子时技能仍然可用，但没有会话引导、压缩后的进度恢复和自动提醒。

## 工作方式

```mermaid
flowchart LR
  A[理解问题] --> B[业务建模] --> S[你定范围] --> C[应用、数据<br/>技术、界面设计] --> D[实现计划] --> E[开发] --> F[验证与评审] --> G[交付]
```

流程按任务大小裁剪：新系统和新功能先完成设计，小改动和缺陷修复直接处理。设计阶段可以用原型或技术验证来确认方案。

### 你与 AI 的分工

| 你 | AI |
| -- | -- |
| 描述目标、场景与限制 | 梳理业务模型，提出方案与建议 |
| 回答只有你知道的问题，决定这次做到哪 | 完成设计、实现与测试，说明依据 |
| 授权开始实施，确认结果 | 记录进展，说明哪些已验证、哪些没有 |

新系统和新功能在详细设计之前，AI 会列出办完整件事的步骤、推荐做到哪、不做的后果，由你确定范围；之后要少做一样，也会先问你。

怎么做的选择，可以逆转的由 AI 先行决定，并在交付时列出清单，便于你事后调整。不可逆的操作需要你明确同意。

### 项目中会产生什么

```text
docs/
├── work/<日期>-<主题>/
│   ├── work.json          # 工作状态：目标、步骤、决定与验收
│   ├── design.md          # 方案对比与设计过程（按需）
│   └── record.md          # 收尾时生成的工作记录
└── architecture/
    ├── business/          # 业务模型与规则
    └── …                  # 应用、数据、技术、界面设计（按需）
```

每条业务规则都有固定编号（如 `R1`），设计、测试和验收记录引用同一编号，可以查到每条规则由哪些测试覆盖、是否验证过。项目已有自己的文档结构和规范时，以项目为准。

## 技能

插件包含 27 个技能。直接描述需求即可，AI 通常会先使用入口技能 `discuss-design-or-build-software-features-and-systems`，再由它按需要转到其他技能，你不需要记住它们的名称。

| 类别 | 技能 | 用途 |
| ---- | ---- | ---- |
| 工作流 | `discuss-design-or-build-software-features-and-systems` `flow-research` `flow-plan` `flow-implement` `flow-ship` | 启动与接续工作、调研选型、制定计划、实施、交付 |
| 架构设计 | `arch-business` `arch-platform` `arch-application` `arch-data` `arch-technology` `arch-ui` | 业务建模、业务域划分，以及应用、数据、技术与界面设计 |
| 开发 | `build-backend-module` `build-web` `build-contract` `build-migration` `build-edge` | 后端模块、前端、接口契约、数据库迁移、在用户机器或不受信环境里运行的程序 |
| 质量 | `qa-verify` `qa-review` `qa-acceptance` `qa-diagnose` `qa-regression` `qa-ux` | 自测、独立评审、验收、问题诊断、回归保护、体验走查 |
| Agent 设计 | `agent-prompt-design` `agent-tool-design` `agent-instructions` `agent-skill-authoring` `agent-eval` | 提示词、工具、项目指令、技能的编写与评估 |

AI 没有自动使用工作流时，可以手动点名：

| 客户端 | 点名方式 |
| ------ | -------- |
| Claude Code | 输入 `/`，选择 `ai4se-workflow:discuss-design-or-build-software-features-and-systems` |
| Codex CLI | 输入 `$` 或运行 `/skills`，选择 `ai4se-workflow:discuss-design-or-build-software-features-and-systems` |
| ChatGPT 桌面应用中的 Codex | 输入 `@`，选择「讨论、设计与开发软件」或本插件。输入 `/` 时不显示技能 |

在 Codex 中，设计、开发等 17 个由入口转到的技能不参与自动选择，仍可以点名使用。

## 自动提醒

插件通过三个钩子帮助 AI 保持流程完整：

| 时机 | 作用 |
| ---- | ---- |
| 会话开始、上下文压缩后 | 引导 AI 进入工作流，并恢复当前目标、进度与待办 |
| 修改代码后 | 新功能还没有工作记录、设计步骤尚未完成，或有内容等待你确认时，提醒 AI 先处理 |
| AI 结束一轮回复前 | 工作记录未更新、验证结果已过期或仍有未完成事项时，提醒 AI 核对 |

提醒不会拒绝操作，也不会修改你的文件。同一问题只提醒一次，每次结束前最多让 AI 多处理一轮，不会形成循环。

会话引导在启用插件的每个项目中都会出现。遗漏提醒只在修改文件之后出现：纯讨论不会触发；项目没有工作记录、本次会话也没有用过本插件的技能时，同样不会触发。用过技能但没有建立工作记录就修改代码的，每个会话最多提醒一次。

触发条件的完整说明见[工程指南](docs/guide.md#自动提醒)。

## 命令行工具

插件附带一个只依赖 Python 标准库的命令行工具，用于查看工作状态：

```sh
python3 <安装目录>/hooks/work.py <命令>
```

| 命令 | 用途 |
| ---- | ---- |
| `check [id]` | 检查工作记录的结构和未完成事项 |
| `resume [id]` | 显示继续工作所需的信息 |
| `pr [id]` | 生成 PR 描述 |
| `record [id]` | 生成便于阅读的工作记录 |
| `show <业务域>` | 汇总一个业务域的规则、验收情况与待确认事项 |
| `audit <起始日期> <截止日期>` | 汇总一段时间内的工作经过与异常 |

省略 `id` 时使用当前工作项。安装目录的查看方法和各命令的统计口径见[工程指南](docs/guide.md#命令行工具)。

## 安全与隐私

- 钩子和命令行工具是随插件安装的 Python 脚本，在本机运行，自身不发起网络请求，也不收集使用数据。
- 钩子读取客户端传入的事件信息，以及当前项目的工作记录、设计文档、文件状态与 Git 信息，不修改项目文件。提醒标记和会话状态保存在 `~/.local/state/ai4se-workflow/`；设置了 `XDG_STATE_HOME` 时保存在该目录下。
- 命令行工具只有 `record` 会写入项目：工作项完成或放弃后，它在工作项目录中生成 `record.md`。
- 建议在信任前查看 [`hooks/`](hooks/) 目录中的源码。

## 兼容性与已知限制

| 环境 | 状态 |
| ---- | ---- |
| Linux（WSL2） | 已在 Claude Code 2.1.354 与 Codex 0.180.0 上走完从设计到测试的流程 |
| macOS | 已验证两个客户端的安装，以及 Claude Code 中的首轮引导 |
| Windows（原生） | 尚未验证 |

- 插件提供方法和提醒，最终效果取决于所用模型。重要的设计和代码仍应由人评审。
- Codex 默认只向模型提供技能名称，是否自动使用工作流由模型判断，不保证每次都会选中。
- 自动提醒只检查工作记录的状态，不评价设计或代码的质量。
- 技能与文档目前仅提供中文版本。

## 文档

- [工程指南](docs/guide.md)：安装核对、提醒规则、命令、更新、迁移与故障排查
- [设计方法](docs/design/README.md)：业务、应用、数据、技术与界面设计方法
- [示例](examples/README.md)：一个共享工作室预约系统的设计示例
- [更新日志](https://github.com/abbish/aicollab-workflow-plugins/blob/main/CHANGELOG.md)
- [问题反馈](https://github.com/abbish/aicollab-workflow-plugins/issues)

## 许可证

[MIT](LICENSE)。其中[视觉走查方法](docs/design/visual-audit.md)改编自 Damir Sokolovsky 的 [unslop](https://github.com/heydamir/unslop)，遵循 CC BY 4.0。
