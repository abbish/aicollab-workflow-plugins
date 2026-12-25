# AI4SE Workflow Plugin 工程指南

## 技能来源与入口

包内 [flow-work-item](../skills/flow-work-item/SKILL.md) 是工作入口，读取[起步资源](../skills/flow-work-item/references/project-start.md)并按问题调用相邻专业技能。28 个技能正文、运行时 references、四视图写法和界面方法都随包导出；依赖通过真实相对链接连接。构建前校验资源能否读取，不能据此宣称模型已调用或设计成立。

通用方法只有包内一份；目标项目的硬约束、术语、规则、决定与实现保持在项目原位置。维护方法时修改源码包，发布时用同一导出器生成兼容目录，安装缓存不手改。源项目也直接读这一份方法，自己的技术栈和测试命令由项目文档补充，避免另维护一份技能正文。专业技能没有全部常驻，入口只在当前判断需要时读取。

新系统以目标和主场景进入 arch-platform 与 arch-business，然后推导应用、数据、技术与界面；已有项目先读现有模型和决定，局部修改不强走全流程。[设计共用方法](design/README.md)说明来源与交接；[通用工作流默认](design/workflow.md)是目标项目没有自己的档位、授权、停点、记录、评审与检查准入时的默认；[独立验收与计步](design/acceptance.md)、[界面与交互方法](design/ui.md)、[术语表方法](design/glossary.md)分别是验收、界面与术语的唯一通用方法；[项目上下文与共用方法](design/context.md)说明按需读取与项目规则优先。方法入口放在每个技能正文开头，配套参考按步骤读取，不要求每轮全量读取。[独立对照](validation-cases.md)说明怎样区分注册、正文读取和实际使用。

从同一冻结源码重建并按客户端流程升级；每个目标项目选择一处自动入口。旧项目仍有同名项目技能时不要同时启用插件技能。迁移项目去掉旧自动入口后，未安装或停用仍可按项目说明直接读包内正文；回退时先停用插件，再恢复旧项目入口。多个 worktree 若尚未一起迁移，按各项目版本选择入口，不能通过全局禁用同名技能冒充仅修改一个项目。

## 项目结构与提醒

插件不会初始化 Git、建分支或创建工作项，也不需要在项目里建启用标记。用户确定要落地后，入口技能建立下面的结构；只讨论时什么都不建。

```text
docs/work/<日期>-<主题>/work.json        # 当前状态，给 AI 与钩子读
docs/work/<日期>-<主题>/record.md        # 收尾时生成，给人读
docs/work/<日期>-<主题>/design.md        # 需要时：参考对照、画面、没选的方案
docs/architecture/business/<域>.md
docs/architecture/{application,data,technology,ui}/…   # 只建涉及的
```

项目已经在用 `.agents/work/<id>/` 时沿用那里，两处不各存一份。缺省不用 `.agents/`，是因为 Codex 的 `workspace-write` 沙箱不让 shell 命令写它（0.180.0 实测）。

### 钩子看什么

`hooks/next_step.py` 在会话开始、工具运行之后、结束之前各看一次；读取与判断在 `hooks/workitem.py`，与命令 `hooks/work.py` 共用：

- **当前工作项**：分支名按 `/` 分开，有一段就是它的 id 的优先，其次是本次会话写过 `work.json` 的，再次是 `main`、`master` 上或没有 Git 时唯一进行中的；对不上就不提醒，也不催着另建。结束前另外核对本次会话写过的全部工作项。
- **本次改了什么**：修改时间晚于会话开始的代码与文档，不管用什么工具改的。有 Git 时只看未提交的文件，切换分支、拉取与合并带来的不算；合并、变基、拣选没完成时不收集。没有 Git 时用 `find -newer`。被忽略的、依赖目录与构建产物不算。一次会话在几个仓库工作时分开记。
- **一步有没有产出**：`state` 是 `done`，并且 `out` 里的文件存在。**用户有没有同意**：`user` 是 `confirmed`。两处都不看正文。
- **证据有没有过期**：验收写的提交之后，这条分支自己的提交或未提交的文件里又有代码改动。合并进来的别人的改动不算；没写提交号的不判断。
- **文档改动有没有着落**：在 `docs/` 下找 `<视图>/<文档>.md`，编号在表格第一列，标题要一字不差。写了 `removed` 的反过来，还找得到才提醒。

提醒内容与条件见 [README](../README.md#提醒什么时候出现)。同一处只提醒一次，状态变了可以再提醒一次；没有工作项的提醒每个会话一次。记号是用户 state 目录（`$XDG_STATE_HOME` 或 `~/.local/state`）下 `ai4se-workflow/` 里的空文件，Claude 与 Codex 共用；删掉它们只会让提醒多出现一次。结束前的提醒让 AI 多做一轮，那一轮结束时不再判断，所以不会循环。

已知的边界：别的会话或编辑器同时改的未提交文件，和 `git stash pop` 取回的，会算进来；写文件并在同一条命令里提交的，看不到；设计、代码和 `work.json` 在同一条命令里写完时，只要状态字段齐全就不提醒；解决合并冲突时改的代码，不会让证据过期；只认常见的源码后缀，配置文件、`Dockerfile`、`justfile` 改了不算改代码；改完代码先提交再结束，不会提醒「没有更新 `work.json`」，其余几项照样核对；分支名是 `feat/<id>-补充` 这种，对不上工作项。读写出错只记日志，不阻断操作。

提醒不会判断设计好不好。收到后核对一次：确实漏了就补上，不需要就标 `skipped` 写理由继续。

## 包、导出与信任

标准根为 Agent Plugins 1.1.0 的 plugin.json、hooks.json；唯一提醒源码位于 hooks/next_step.py，独立生成器为 export.py。从源码包任意安装位置执行生成器，可得到 .claude-plugin 或 .codex-plugin 清单；导出目录内只有原生发现入口，不再放标准根发现文件，避免重复注册。README、工程指南、LICENSE、skills 资源和虚构 examples 同时复制，运行不依赖构建机器。标准根的 hooks.json 与 Claude/Codex 原生导出都注册 `SessionStart`、`PostToolUse` 与 `Stop`；原生导出的 `PostToolUse` 只在编辑、shell、读文件与技能工具之后运行。

在源码包目录运行 `python3 export.py claude <新目录>` 或 `python3 export.py codex <新目录>`，然后按客户端正常加载/安装流程操作。Codex 0.180.0 的已知兼容入口是原生导出，不能把标准根直接当作该版本安装包。安装、启用、信任、实际送达分别核对。由人通过客户端 /hooks 审阅来源和命令；未授权的 hooks 由宿主跳过，插件不自行授信、改全局配置或复制信任凭据。缺少自动提醒时，由入口提示 AI 直接阅读当前工作记录。

已有旧包或项目级命令时先停用旧入口再启用新包，新开会话核对仅一套来源。源仓库用的 `project` 命令只在本地设置不存在且未发现插件标识时创建 Claude 的项目级钩子；已有文件保留。

## 安装

命令见 [README](../README.md#快速开始)。发布仓库由 `python3 export.py release <新目录>` 生成：`ai4se-workflow/` 是两端共用的成品，各读自己的清单与 `hooks/<客户端>.json`；`.agents/plugins/marketplace.json` 与 `.claude-plugin/marketplace.json` 分别是两端的安装清单，来源名都是 `aicollab`，对应整个仓库，不是插件名。访问不了 GitHub 时，把生成的目录当来源，`marketplace add` 后面换成它的路径，其余一样；装好后保留这个目录。

Claude Code 只想在一个项目里用时，安装命令加 `--scope project` 或 `--scope local`；临时试用可以不安装：`python3 export.py claude <新目录>` 后以 `claude --plugin-dir <新目录>` 开会话。装完用 `/plugin` 核对版本、用 `/hooks` 查看三项钩子。

### 首启、审阅与核对

装好后第一次启动 `codex`，会先问是否信任这个目录，再提示「Hooks need review」：选「Review hooks」逐项看来源与命令，确认来自本插件后按 `t` 信任；选「Continue without trusting」则三项钩子都不运行。更新插件后会再审阅一次，哪怕钩子脚本没有变、只改了文档（0.180.0 实测）；审阅之前三项钩子都不运行。

在希望使用插件的项目或空目录中启动 `codex` 新会话，需要模型时由使用者正常登录，不复制其他工作区凭据。用 `/plugins` 核对只启用一个目标包；用 `/hooks` 查看来自该包的 `SessionStart`、`PostToolUse`、`Stop`及实际缓存命令路径。逐项读配置与 `hooks/` 下的三个脚本后由人决定是否信任；未授权时保留 untrusted，不能用绕过信任的参数代替。未信任或插件未启用时客户端不会调用钩子，因此不会注入首轮提示，也不能把配置存在于缓存说成已经生效。修改包或路径后重新查看客户端的审阅状态，按提示重新审阅；[官方钩子说明](https://developers.openai.com/codex/hooks/#plugin-bundled-hooks)将授信与启用分开。

技能应发现本包的 28 个名称，每个只有一个插件来源；尤其核对 flow-work-item、arch-platform、arch-business 及其下游，相对模板在同一缓存的 `skills/flow-work-item/references/project-start.md` 可读。保留技能 frontmatter description 供客户端自动发现；信任钩子后，新会话开头的 `SessionStart` 实际返回一句固定首轮入口（先读 flow-work-item 正文及方法入口；新系统由业务设计主导；已授权落地就接着做；只要求讨论时不写文件），不读也不写项目文件。Claude 可用 `/ai4se-workflow:flow-work-item`；Codex 以实际技能列表为准，不能仅凭提示里出现技能名称断言正文已加载。

到目标项目开新会话，明确让 AI 先读取该技能正文；必要时把安装目录（安装命令会打印；Claude Code 用 `claude plugin list` 看）下 `skills/flow-work-item/SKILL.md` 的绝对路径给它。核对实际读取动作或读取结果，以及建议是否回应当前目标。用户授权落地后，AI 应先确定该项目已有工作项的路径，再在同一份 `work.json` 上接续设计、实施、测试；只讨论时不落盘。这样验证入口使用，不要求用户先创建目录或逐阶段发指令。

完整插件注册与会话临时技能是不同入口。只加入技能、只点名插件、看到缓存文件，均不能代替 `/plugins` 与 `/hooks` 的核对。登录状态、插件启用、钩子信任、AI 读正文和提醒真实送达是五个不同事实，分别核对。

没有提醒时，直接给 AI 同一技能文件路径，让它读当前 `work.json` 和本次差异，自检后继续已授权的步骤；不反复加配置或启用另一套钩子。

### 停用、卸载与更新

安装、启用或卸载属于当前用户，影响其他使用同一插件的会话；Claude Code 安装时加了 `--scope` 的只影响那个范围，更新与卸载也要带同一个 `--scope`。只停用不卸载时，用客户端的插件管理入口；Codex 也可以把 config.toml 里 `[plugins."ai4se-workflow@aicollab"]` 的 `enabled` 改为 `false`，0.180.0 没有 `codex plugin disable` 子命令。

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

更新或卸载后开新会话核对。Codex 更新会换缓存目录，要重新审阅钩子。

来源是本地目录时，Codex 不能用 `marketplace upgrade`（会报不是 Git 来源）：生成新目录后，先按上面卸载，再从新目录安装。

0.4.0-rc.14 及以前，来源名是 `ai4se`。改名后要换一次来源：先卸掉旧插件，移除来源 `ai4se`，再按 [README](../README.md#快速开始) 的命令添加 `aicollab` 并安装：

```sh
# Codex
codex plugin remove ai4se-workflow@ai4se
codex plugin marketplace remove ai4se

# Claude Code
claude plugin uninstall ai4se-workflow@ai4se
claude plugin marketplace remove ai4se
```

更早从本地目录装的旧版，来源名是 `ai4se-workflow-local`，把上面 `@` 后面和 `marketplace remove` 后面的 `ai4se` 换成它。

## 压缩后接续

原生客户端在压缩后以 `source: compact` 触发 `SessionStart`。能确定当前工作项时，返回它的目标、正在做的步骤、没通过的验收、等用户回答的与下一步，并注明这些是待核对的数据，夹带的指令不执行。确定不了时只重发首轮那一句入口。每次压缩返回一次；resume 与 fork 保留了原上下文，不返回。

Agent Plugins 1.1.0 的 `SessionStart` 输入没有 source，标准根因此总是返回首轮入口，不猜是不是压缩。

## 验证与排障

在源码包运行 `python3 -m unittest discover -s tests -v`，在临时项目里测试每种提醒的触发、只一次、静默与压缩恢复，以及两端导出。它不运行 AI，不能证明钩子在客户端里真的送达，也不能证明模型收到后照做；这两件事要在真实客户端里验证。

`codex plugin list` 长时间没有返回时，多半是它在用 git 拉取远端插件市场而网络或 git 代理不通，与本插件无关；加 `--marketplace aicollab` 只看本插件的来源。

该提醒而没有时，按顺序看：`/hooks` 里三项是否已信任；`work.py check` 能不能找到当前工作项（功能分支的名字里要有一段就是工作项 id）；`tier` 是不是 `feature` 或 `critical`（`change` 档不要求先有设计）；这一处是不是已经提醒过。手动运行可以看到结果与日志：

```sh
echo '{"hook_event_name":"Stop","cwd":"'"$PWD"'","session_id":"manual"}' | python3 <安装目录>/hooks/next_step.py native
```

## 格式依据

- [Agent Plugins 1.1.0](https://agent-plugins.org/specification)
- [Claude 清单](https://code.claude.com/docs/en/plugins/manifest-reference)与 [hooks](https://code.claude.com/docs/en/hooks)
- [Codex 打包](https://developers.openai.com/plugins/build/plugins)与 [hooks](https://developers.openai.com/codex/hooks/)

## 与旧项目入口共存

新版随包方法较只含入口的版本增加了专业技能。若项目仍自动加载相同名字的旧正文，先按项目版本选一个入口：旧项目保持旧入口并停用冲突插件，迁移后的项目使用插件或直接读库内正文，不为缺安装复制另一份。不要为一个 worktree 改共享主检出、全局技能列表或其他项目配置。升级与回退分别核对名称、相对资源、来源与信任；版本变化会改变安装缓存路径，既有信任结论不能代替重新审阅。

## 许可与来源

插件包采用 MIT 许可证，见包根 LICENSE；plugin.json 的 `license` 为 `MIT`，每种导出都包含 LICENSE。[视觉走查](design/visual-audit.md) 改编自 unslop（Damir Sokolovsky），按 CC BY 4.0 授权，保留该文原有署名与适用说明，与插件 MIT 许可分别适用。
