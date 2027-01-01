# 更新日志

本文件记录使用者能看到的变化，格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)。

## [0.4.0-rc.21] - 2026-12-29

### 变更

- **这次做到哪由你定**：此前 AI 会自行按最小版本写验收，把没做的列为「不做」。现在新系统和新功能在业务谈清之后，AI 用用户故事地图列出办完整件事的步骤，给出推荐和不做的后果，问你一次再往下设计。你说「你定就行」时也会问；明确说范围也由 AI 定，或已经写明做哪些、不做哪些时不再问。
- 默认做你要的全部。中途做不完、做不通，AI 要先问你，不能自行缩小。「最薄的一条路径」只用来安排施工的先后。
- 独立评审会核对范围：少做的内容没有你同意的原话，要求修改。

### 新增

- 工作记录增加 `scope` 步骤，记下你确定范围时的原话；`not_doing` 的每一项可以写明你的原话。以前的写法仍然有效。
- 还没定范围就开始写代码时，提醒 AI 一次。

## [0.4.0-rc.20] - 2026-12-25

### 变更

- **重写各专项技能与主要的方法文档**：专项技能围绕四件事展开：要达成什么、用哪种成熟的专业方法思考、能力强的模型在这里仍容易犯的错、交付什么。方法直接点名并说明何时用，例如领域驱动设计、C4、质量属性场景、扩展与收缩迁移、等价类与边界值、Nielsen 可用性原则、WCAG。去掉了只适用于个别项目的约定、过程说明与决定记录，篇幅明显缩短。
- `build-python-module` 改名为 `build-backend-module`，不再限定 Python。
- `build-edge` 改为面向所有在用户机器或不受信环境里运行的程序，重点是最小权限与信任边界。

### 移除

- `arch-deck`（方案演示稿）移出插件。需要演示稿时，直接让 AI 根据设计文档制作。

## [0.4.0-rc.19] - 2026-12-25

### 变更

- 三个钩子有了说明文字：ChatGPT 桌面应用的钩子列表中不再都显示为「Hook 1」，而是「1 - 载入工作流指引与上次进度」「1 - 检查是否漏了工作步骤」「1 - 核对工作记录是否更新」。钩子做的事没有变化。

## [0.4.0-rc.18] - 2026-12-25

### 变更

- **说想法时先一起设计**：入口技能改为引导 AI 在用户说「我想做一个…」「帮我设计…」时每轮只谈一处，先谈现在怎么做、哪里最麻烦，问一个问题后停下等回答，谈定后再写文档和代码。
- 要求已经具体，或说「你定就行」「直接做」时，仍由 AI 自己推进。
- 目前只在 Codex CLI 中用少量对话试过；讨论复杂系统时，后面几轮的回复仍可能偏长或列出功能表。

## [0.4.0-rc.17] - 2026-12-25

### 新增

- 技能在 Codex 的选择列表中显示中文名称与说明，插件信息中增加详细介绍与示例请求。
- 文档说明如何在 ChatGPT 桌面应用中信任钩子，以及在各客户端中如何点名使用技能。

### 变更

- **入口技能改名**：`flow-work-item` 改为 `discuss-design-or-build-software-features-and-systems`。Codex 默认只向模型提供技能名称，新名称让 AI 在用户只描述业务需求时更容易选中入口。
- 在 Codex 中，17 个由入口转到的技能不再参与自动选择，仍可以点名使用。Claude Code 不受影响。

## [0.4.0-rc.16] - 2026-12-25

### 新增

- 增加更新日志与贡献指南。
- 插件信息中增加作者、主页、代码仓库与关键词。

### 变更

- 重写首页、插件说明与工程指南，补充提醒的触发条件、安全说明、兼容性与已知限制。

## [0.4.0-rc.15] - 2026-12-25

### 变更

- **需要手动迁移**：插件集的名称由 `ai4se` 改为 `aicollab`，安装命令改用 `ai4se-workflow@aicollab`。步骤见[迁移说明](ai4se-workflow/docs/guide.md#从旧版本迁移)。
- 插件集在 Codex 中的显示名改为 AI Collab。
- 许可证的版权人改为 aicollab，许可证仍为 MIT。

## [0.4.0-rc.14] - 2026-12-25

### 新增

- 支持在 Claude Code 与 Codex 中从 GitHub 仓库直接安装。
- 增加命令行工具，用于检查、接续和汇总工作记录。
- 增加界面模式参考、工作记录与沟通写法三类方法文档。

### 变更

- 工作记录改用结构化的 `work.json`，自动提醒依据其中的状态判断。
- Python 的最低版本由 3.12 降为 3.9。

0.4.0-rc.14 之前的版本仅用于小范围试用，不再单独列出。

[0.4.0-rc.21]: https://github.com/abbish/aicollab-workflow-plugins/compare/v0.4.0-rc.20...v0.4.0-rc.21
[0.4.0-rc.20]: https://github.com/abbish/aicollab-workflow-plugins/compare/v0.4.0-rc.19...v0.4.0-rc.20
[0.4.0-rc.19]: https://github.com/abbish/aicollab-workflow-plugins/compare/v0.4.0-rc.18...v0.4.0-rc.19
[0.4.0-rc.18]: https://github.com/abbish/aicollab-workflow-plugins/compare/v0.4.0-rc.17...v0.4.0-rc.18
[0.4.0-rc.17]: https://github.com/abbish/aicollab-workflow-plugins/compare/v0.4.0-rc.16...v0.4.0-rc.17
[0.4.0-rc.16]: https://github.com/abbish/aicollab-workflow-plugins/compare/v0.4.0-rc.15...v0.4.0-rc.16
[0.4.0-rc.15]: https://github.com/abbish/aicollab-workflow-plugins/compare/v0.4.0-rc.14...v0.4.0-rc.15
[0.4.0-rc.14]: https://github.com/abbish/aicollab-workflow-plugins/tree/v0.4.0-rc.14
