# AI4SE Workflow Plugin

这个插件帮助 AI 从业务问题形成有依据的设计，再接续实施、验证与交付。入口按当前问题读取专业方法：先厘清目标、职责和业务模型，再推导应用、数据、技术与界面；已有项目沿用本地设计和约定。规则编辑与长对话压缩后的轻量提醒帮助减少漏步，但不替代专业判断、测试或独立验收。

## 快速开始

Codex 用户需要安装完整插件；仅把技能加入当前会话，不会同时注册钩子。从本仓库页面取得源码后，进入包含 `export.py` 的目录。先运行 `codex --version` 和 `codex login status`；下面使用已核对的 Linux/WSL Codex 0.180.0，本机 Python 需为 3.12+。未登录时由本人正常登录，不复制其他会话的凭据。

先用 `codex plugin marketplace list --json` 查看来源。已有 `ai4se-workflow-local`、旧包或同名项目钩子时，按[更新与停用](docs/guide.md#停用卸载与更新)处理；不要覆盖已有来源或双重启用。首次使用在源码目录执行：

```sh
python3 export.py codex-source ../ai4se-workflow-source
codex plugin marketplace add ../ai4se-workflow-source --json
codex plugin add ai4se-workflow@ai4se-workflow-local --json
```

每条命令成功后再执行下一条；目标目录须不存在。生成器只创建独立来源，后两条由客户端注册、安装；它们不会登录或授信。然后到**要工作的项目或空目录**启动新的 `codex` 会话，不在插件源码目录做业务工作。

在 `/plugins` 确认目标版本已启用，在 `/hooks` 确认同一插件来源的 `PostToolUse`、`Stop`、`SessionStart`（新会话 `startup` 与压缩 `compact` 两个 matcher）三项。由本人查看命令和源码后决定是否信任；看到技能不等于三项钩子可运行，未信任时钩子不会执行，也就没有首轮提示，仍可直接把入口正文路径交给 AI。首次可以这样告诉 AI：

> 请先读取 AI4SE Workflow Plugin 的 flow-work-item 技能正文，再处理我的目标：[描述问题]。已有记录先接续同一份；信息不足先给建议并问最关键的决策，信息充分则按我的授权推进。此次[只讨论 / 落地实施]，目标目录是[项目路径]。

应能看到 AI 实际读取正文、给出贴合目标的建议或行动，以及需要持续工作时使用的 brief/journal 路径；只复述技能名不算验证完成。启用插件并信任钩子后，新会话开头由 `SessionStart` 返回一句固定的首轮入口，提示先读 flow-work-item 正文及其方法入口，按其中路由与用户授权推进，用户只要求讨论时不写文件；钩子本身不读项目文件、不写项目文件，也不依赖项目启用标记。若客户端未加载技能，可直接给它[同一正文](skills/flow-work-item/SKILL.md)的本地路径；没有自动提醒时按正文自检和接续，不伪造钩子回执。不能创建启用标记、记录无可识别的 brief 或记录不可写时，AI 应明确说明自动提醒尚不可用，交付原记录路径并直接接续；不复制另一份记录或放宽权限。入口、信任、真实送达的[核对与回退](docs/guide.md#首启审阅与核对)分开说明。

Claude 用户仍可运行 `python3 export.py claude /absolute/new-claude-package`，再以 `claude --plugin-dir /absolute/new-claude-package` 开新会话，按本人的信任设置启用。插件与项目钩子只选一种。

## 从目标接续

不需要知道阶段名或准备模板。包内工作入口先给建议；只讨论时不创建项目文件。单独确认设计不等于要求实施；已有明确落地授权时也不逐阶段重问。用户要求落地后，AI 在目标项目复用或按需建立一份记录，再推进设计、实现和验证，不要求逐阶段催促。专项技能缺席时仍按入口中的最小成果继续；缺环境或权限如实说明，不假装完成。阶段交接与交付先给简短决策摘要，区分已定、授权代定、建议及待答，并说明首次试用条件和真机/模拟验证边界；长细节按需展开。

Claude 的显式技能名为 `ai4se-workflow:flow-work-item`（命令加 `/`）；Codex 从实际技能列表选择本插件的 `flow-work-item`，不要把 Claude 的命名空间当作所有客户端的调用命令。未安装或停用仍可直接读同一正文及相对模板。

## 使用与范围

需要 Python 3.12+、Git（已有 Git 项目）和 Linux/WSL。项目中的 `.agents/ai4se-workflow.enabled` 空文件表示启用，工作项可放在 `.agents/work/<id>/` 或项目已有的 `docs/work/<id>/`，只沿用其中一份 brief/journal，业务规则使用 `docs/architecture/business/<域>.md` 的单行 R 表。无标记时项目级提醒不写项目文件：规则自检与压缩恢复保持静默；插件级的新会话首轮固定入口只由插件启用与钩子信任控制，出现一次即结束，不写入任何项目文件。新项目可没有 Git、README、Python 包或启用标记；只有一个进行中的工作项时不依赖工作分支。两处多项或同名记录无法唯一确定时，不猜选或写入，并记录如何直接阅读原记录的降级提示。

编辑规则后，客户端的工具完成事件给当前 AI 一次提醒。AI 先看差异：不改业务含义时可简记依据；业务变化或无法确定时核对设计与具体测试断言，把依据或缺口写进 journal，并附提示给出的回执。只找到用例的部分标为待核。结束前缺回执时最多续做一次；相同内容已有回执后不重复。回执不代表测试或验收通过。

原生客户端在会话开始（`startup`）时由 `SessionStart` 返回固定首轮入口；在压缩后（`compact`）只提示一次读取当前工作记录，找回阶段、已确认项和待办，再按需阅读当前技能。标准根不含 `source`，其 `SessionStart` 只提供首轮固定入口，不猜压缩。它不读取转录，不把记录正文拼入指令，不通过结束事件反复恢复。讨论阶段尚无工作项时不提供记录恢复。

## 管理与边界

包标识为 `ai4se-workflow`。`python3 export.py codex <新目录>` 仍可只生成 Codex 原生包；`codex-source` 同时生成该包及一个本地来源清单，不是新的规则判定。标准根格式与客户端兼容入口不同，Codex 0.180.0 使用导出目录。

只停用一个项目时移除该项目的 `.agents/ai4se-workflow.enabled` 标记；这只关闭该项目的规则自检与压缩恢复，技能仍可直接阅读。插件启用且钩子已信任时，新会话开头仍会出现一次固定的首轮入口；要完全静默，需在客户端停用该插件或不信任钩子。完整卸载由使用者执行：

```sh
codex plugin remove ai4se-workflow@ai4se-workflow-local --json
codex plugin marketplace remove ai4se-workflow-local --json
```

插件安装和卸载影响当前客户端用户下使用它的会话，新会话再核对；不要为了停一个项目而改其他项目配置。旧包 `ai4se-rule-next-step` 需先停用。源码生成器不改目标项目、全局设置或信任。

[工程指南](docs/guide.md)说明配置、启停、信任、兼容和排障。在源码包运行机械回归：`python3 -m unittest discover -s tests -v`。脚本与 Git 测试不等于客户端模型读取正文、自动阶段接续或原生事件送达。

## 专业方法如何使用

向 AI 说明要解决的业务问题即可，不必指定技能名或先建文件。入口先判断是新系统、存量变化还是局部修改，按需读取专业技能正文与相对参考；只看到技能名称不能算已使用。先给建议、依据与关键未决项，细节按需展开。仅讨论时不落盘；接受设计不自动授权实施，已有实施授权则继续复用。

本包提供 28 个技能，覆盖工作流、四视图与界面、Agent 设计、实现及质量方法。设计从角色、对象关系、生命周期、转移、规则和正常/异常场景推导，规则表不是整个业务模型。语言、框架、数据库和发布条件从目标项目核实，不由插件预设。可查看[设计方法](docs/design/README.md)、[通用工作流默认](docs/design/workflow.md)、[独立验收与计步](docs/design/acceptance.md)、[界面与交互方法](docs/design/ui.md)、[术语表方法](docs/design/glossary.md)、[随包虚构示例](examples/README.md)和[独立对照办法](docs/validation-cases.md)。这些通用方法在包内只有一处；目标项目已有自己的规范时以项目规则为准，没有时直接按包内方法推进，不要求用户先准备文件或特定命令。每个技能的方法入口放在正文开头，配套参考按当前步骤读取，不要求一次全部读完。

技能是方法，项目代码、测试服务、账号、外部工具和独立评审者并不随包提供。缺少这些条件时明确列出未完成部分；不会用模板填满或机械校验通过冒充设计有效。未安装插件也可从本目录直接阅读 skills/flow-work-item/SKILL.md 及其链接。

## 许可

本插件包采用 MIT 许可证，见 [LICENSE](LICENSE)，导出到 Claude、Codex 与 codex-source 时一并复制。[视觉走查](docs/design/visual-audit.md) 改编自 [unslop](https://github.com/heydamir/unslop)（Damir Sokolovsky），按 CC BY 4.0 授权并保留原署名与适用说明；该文的 CC BY 4.0 来源署名不因本包 MIT 许可改变。
