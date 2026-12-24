# AI4SE Workflow Plugin 工程指南

## 技能来源与入口

包内 [flow-work-item](../skills/flow-work-item/SKILL.md) 是工作入口，读取[起步资源](../skills/flow-work-item/references/project-start.md)并按问题调用相邻专业技能。28 个技能正文、运行时 references、四视图写法和界面方法都随包导出；依赖通过真实相对链接连接。构建前校验资源能否读取，不能据此宣称模型已调用或设计成立。

通用方法只有包内一份；目标项目的硬约束、术语、规则、决定与实现保持在项目原位置。维护方法时修改源码包，发布时用同一导出器生成兼容目录，安装缓存不手改。源项目也直接读这一份方法，自己的技术栈和测试命令由项目文档补充，避免另维护一份技能正文。专业技能没有全部常驻，入口只在当前判断需要时读取。

新系统以目标和主场景进入 arch-platform 与 arch-business，然后推导应用、数据、技术与界面；已有项目先读现有模型和决定，局部修改不强走全流程。[设计共用方法](design/README.md)说明来源与交接；[通用工作流默认](design/workflow.md)是目标项目没有自己的档位、授权、停点、记录、评审与检查准入时的默认；[独立验收与计步](design/acceptance.md)、[界面与交互方法](design/ui.md)、[术语表方法](design/glossary.md)分别是验收、界面与术语的唯一通用方法；[项目上下文与共用方法](design/context.md)说明按需读取与项目规则优先。方法入口放在每个技能正文开头，配套参考按步骤读取，不要求每轮全量读取。[独立对照](validation-cases.md)说明怎样区分注册、正文读取和实际使用。

从同一冻结源码重建并按客户端流程升级；每个目标项目选择一处自动入口。旧项目仍有同名项目技能时不要同时启用插件技能。迁移项目去掉旧自动入口后，未安装或停用仍可按项目说明直接读包内正文；回退时先停用插件，再恢复旧项目入口。多个 worktree 若尚未一起迁移，按各项目版本选择入口，不能通过全局禁用同名技能冒充仅修改一个项目。

## 项目结构与启用

插件不会自动初始化 Git、建分支或创建工作项。用户确定要落地后，入口技能可按授权建立以下项目结构；仅讨论时无需创建。启用标记为空文件，取消启用只需由使用者移除该文件。不要在机器根目录或共享父目录放标记。

```text
.agents/ai4se-workflow.enabled
.agents/work/<id>/brief.md
.agents/work/<id>/journal.md
# 或项目已有 docs/work/<id>/brief.md 与 journal.md，只选一处
docs/architecture/business/<域>.md
```

brief 沿用简单 frontmatter：`id`、`title`、`tier`、`status`。`status: active` 表示进行中；它须在文件开头两行 `---` 之间独占一行，暂不接受 YAML 引号或内联注释。journal 是自由 Markdown，收到提醒后附原样的 `<!-- rule-self-check: … -->` 回执，不手工造回执。

脚本从事件 cwd 向上找到最近启用标记，遇到未启用的嵌套 Git 根停止。仅在 `.agents/work/*/brief.md` 与 `docs/work/*/brief.md` 中找当前记录：分支末段恰好对应一项时使用它，没有分支对应项或没有 Git 时，仅在两处合计恰好一个 active 项时使用。分支在两处对应同名项时不猜选，其他 active 项也不能替它消歧。提醒、回执、scratch 和压缩补读全部沿用所选记录，不迁移或复制正文。零项或多项无法确定时无写入，并在 stderr 记可操作的降级原因；该诊断是否显示给模型由宿主决定，不称作原生回注已送达。

项目已有其他自由格式记录时继续使用，不为启用插件强制复制成两份。若不满足上述可机械定位的 brief 结构，AI 应说明当前自动提醒不可用，直接读取已有记录与本次差异完成自检、留下同一恢复路径；只有用户本来就需要规范化记录时才原地补必要信息，不另建指针台账。

`.agents` 不存在不等于不可写，只有实际操作失败才报告权限问题。不能创建启用标记时保持未启用，不改目录权限、不提权；入口技能仍可读取并接续已有记录，但钩子不会送达。启用标记已存在且可读时，`.agents` 只读不影响可写的 docs/work 记录；若记录或其 scratch 不可写，保留原权限和记录，stderr 会说明自动提醒未完成，按原路径手动自检并在可用回复中交接。不要伪造回执或宣称自动能力正常。未启用项目始终静默、无写入。

已有 HEAD 的 Git 项目只比较已跟踪或已暂存文件与 HEAD；尚未纳入 Git 的新文档不在该差异中，不能据此宣称捕获任意编辑；提交兜底仅比较本次 index，保留 GIT_INDEX_FILE。没有 HEAD 时（含无 Git），首次将已有单行 R 表作为尚未提交输入；相同输入依原回执去重。无基线时不能据此推断历史删行，也不将静态全表读取说成 Git 差异。Git 不是使用入口技能和记录工作的前置条件。

回执去重留在当前工作项的 `scratch/rule-next-step.json`：每条 R 只保留最近一次有回执的变更前后行摘要。多条规则共同自检后，分批暂存或提交同一内容不再提醒；途中又改、只检查过部分、换工作项或 journal 中回执被删除时不能复用该覆盖。无 Git 时变更前为空，保留相同输入去重；这不是业务语义判断或验收结果。旧版已清空的缓存无法还原逐条覆盖，升级后可能需要补一次当前变更的自检，不改写旧 journal。

## 包、导出与信任

标准根为 Agent Plugins 1.1.0 的 plugin.json、hooks.json；唯一提醒源码位于 hooks/next_step.py，独立生成器为 export.py。从源码包任意安装位置执行生成器，可得到 .claude-plugin 或 .codex-plugin 清单；导出目录内只有原生发现入口，不再放标准根发现文件，避免重复注册。README、工程指南、LICENSE、skills 资源和虚构 examples 同时复制，运行不依赖构建机器。标准根的 hooks.json 与 Claude/Codex 原生导出都注册 `SessionStart` 首轮固定入口（原生另含 `^startup$` 与 `^compact$` 两个 matcher），并保留 `PostToolUse` 与 `Stop`。

在源码包目录运行 `python3 export.py claude <新目录>` 或 `python3 export.py codex <新目录>`，然后按客户端正常加载/安装流程操作。Codex 0.180.0 的已知兼容入口是原生导出，不能把标准根直接当作该版本安装包。安装、启用、信任、实际送达分别核对。由人通过客户端 /hooks 审阅来源和命令；未授权的 hooks 由宿主跳过，插件不自行授信、改全局配置或复制信任凭据。缺少自动提醒时，由入口提示 AI 直接阅读当前工作记录。

已有旧包或项目级命令时先停用旧入口再启用新包，新开会话核对仅一套来源。仓库兼容的 project 初始化命令只在本地设置不存在且未发现新旧插件标识/脚本时创建配置；已有文件保留，不能假定 setup 已更新旧路径。Git 兜底只覆盖提交或分支切回，无法捕获未提交直接结束。

## Codex 从零安装

以下面向 Linux/WSL 的 Codex CLI 0.180.0，使用本地原生包，不需要私有仓库、原工程命令或网络 marketplace。标准 Agent Plugins 1.1.0 与客户端版本是两回事；本版本使用 `.codex-plugin/plugin.json` 兼容入口。先查看 `codex --version`；其他版本按该版帮助核对，不将发现或安装成功当成钩子已执行。

从源码发行页下载或克隆后，进入**包含 export.py 的源码包根目录**；发行地址与可访问性由发行方提供，不要求访问插件作者的项目。先运行 `codex login status` 确认当前客户端用户的登录状态；安装成功不等于已登录，已登录也不等于插件或钩子已启用。

首次使用先执行 `codex plugin marketplace list --json`。若已有 `ai4se-workflow-local`，停下并按下文更新，不覆盖现有来源。旧包、同名项目级钩子应先由使用者停用。以下三步分别是生成来源、注册来源、安装完整插件；每步成功后再继续：

```sh
python3 export.py codex-source ../ai4se-workflow-source
codex plugin marketplace add ../ai4se-workflow-source --json
codex plugin add ai4se-workflow@ai4se-workflow-local --json
```

目标目录须不存在；生成器遇到已有目录会失败并保留原文件，不安装、不改用户配置或信任。`codex-source` 调用同一 `export("codex", …)`，再写下列最小来源清单，免去使用者手工组装。保存该来源目录，以后升级或回退从确定版本重建。

```json
{
  "name": "ai4se-workflow-local",
  "plugins": [{
    "name": "ai4se-workflow",
    "source": {"source": "local", "path": "./plugins/ai4se-workflow"},
    "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
    "category": "Productivity"
  }]
}
```

`source.path` 相对独立来源的根目录，不是相对 `.agents/plugins/`。目录结构是 `.agents/plugins/marketplace.json` 与 `plugins/ai4se-workflow/` 并列；后者必须是完整原生导出，不能指向标准源码根或作者工作区软链。来源目录只保存安装来源，不要将其中生成的本机登记快照发布出去。此做法与 [官方本地 marketplace 格式](https://developers.openai.com/plugins/build/plugins#install-a-local-plugin-manually)一致。

安装输出应只有目标 `pluginId=ai4se-workflow@ai4se-workflow-local`，版本与源码 plugin.json 一致，`installed=true`、`enabled=true`；记录返回的 `installedPath`。在该 CLI 的默认用户目录中，缓存按 `plugins/cache/<来源名>/ai4se-workflow/<版本>` 分开。技能和钩子实际从安装缓存读取，不是从来源目录即时运行。未登录也可能完成本地安装；清单中的 `ON_INSTALL` 不能替用户登录或授信。

### 首启、审阅与核对

在希望使用插件的项目或空目录中启动 `codex` 新会话，需要模型时由使用者正常登录，不复制其他工作区凭据。用 `/plugins` 核对只启用一个目标包；用 `/hooks` 查看来自该包的 `PostToolUse`、`Stop`、`SessionStart`（`^startup$` 首轮入口与 `^compact$` 压缩恢复）及实际缓存命令路径。逐项读配置与 `hooks/next_step.py` 后由人决定是否信任；未授权时保留 untrusted，不能用绕过信任的参数代替。未信任或插件未启用时客户端不会调用钩子，因此不会注入首轮提示，也不能把配置存在于缓存说成已经生效。修改包或路径后重新查看客户端的审阅状态，按提示重新审阅；[官方钩子说明](https://developers.openai.com/codex/hooks/#plugin-bundled-hooks)将授信与启用分开。

技能应发现本包的 28 个名称，每个只有一个插件来源；尤其核对 flow-work-item、arch-platform、arch-business 及其下游，相对模板在同一缓存的 `skills/flow-work-item/references/project-start.md` 可读。保留技能 frontmatter description 供客户端自动发现；信任钩子后，新会话开头的 `SessionStart` 实际返回一句固定首轮入口（先读 flow-work-item 正文及方法入口，按其中路由与用户授权推进，用户只要求讨论时不写文件），不依赖项目标记、不读也不写项目文件。Claude 可用 `/ai4se-workflow:flow-work-item`；Codex 以实际技能列表为准，不能仅凭提示里出现技能名称断言正文已加载。

到目标项目开新会话，明确让 AI 先读取该技能正文；必要时把安装返回的 `installedPath` 下 `skills/flow-work-item/SKILL.md` 的绝对路径给它。核对实际读取动作或读取结果，以及建议是否回应当前目标。用户授权落地后，AI 应先确定该项目已有工作项的路径，再在同一 brief/journal 接续设计、实施、测试；只讨论时不落盘。这样验证入口使用，不要求用户先创建目录或逐阶段发指令。

完整插件注册与会话临时技能是不同入口。只加入技能、只点名插件、看到缓存文件，均不能代替 `/plugins` 与 `/hooks` 的三项核对。登录状态、插件启用、钩子信任、AI 读正文和真实事件送达是五个不同事实。实际规则编辑后应核对该会话收到提醒并写入真实自检依据；没有此过程不记录“已自动触发”。Orca 已开会话是否热加载、真实 compact 是否送达仍须单独核对。

无法自动触发时，先直接给 AI 同一技能文件路径，让它读当前 brief/journal 和本次差异，做自检后继续已授权步骤；只写普通记录，不伪造回执，也不反复加配置或启用另一套钩子。AI 只定位用例仍标待核，应说明具体断言能证明什么。暂停时交付同一记录路径和下一步，恢复不再建一套记录。钩子不负责从设计自动派发实施或测试，阶段接续由 AI 按入口正文完成。

### 停用、卸载与更新

仅停一个项目时移除该项目的 `.agents/ai4se-workflow.enabled`；钩子安静退出，但技能仍可阅读。客户端安装、启用或卸载属于当前用户，影响其其他使用同一插件的会话，不把它说成只影响当前项目。保留安装文件的停用使用客户端插件管理入口，或仅将现有 config.toml 中 `[plugins."ai4se-workflow@ai4se-workflow-local"]` 的 `enabled` 改为 `false`，不要覆盖整个文件、重复追加同名表或修改其他包。新会话中目标技能和三个钩子应不再出现；恢复该项为 `true` 后仍须核对信任。0.180.0 没有 `codex plugin disable` 子命令，不用猜测的命令代替核对。若要直接停止使用并卸载，可复制执行：

```sh
codex plugin remove ai4se-workflow@ai4se-workflow-local --json
codex plugin marketplace remove ai4se-workflow-local --json
codex plugin marketplace list --json
codex plugin list --json
```

卸载后新会话中该包的技能和三个钩子应不再出现；其他来源应保留。以上命令不删除生成的本地来源目录，使用者确认不再需要后自行清理。更新时先停用/卸载旧包、移除旧来源登记，保留旧来源以便回退，再从新冻结源码重做三步安装；旧来源和配置其他项不会被覆盖。换版本会换缓存目录，即使钩子字节相同也必须重新核对来源和客户端审阅状态，不沿用上个路径的“已信任”结论。

## 压缩后接续

Claude 和 Codex 原生定义都注册 `SessionStart` 的 `^startup$` 与 `^compact$` 两个 matcher。脚本按 source 区分：`startup` 只返回固定首轮入口（一两句，钩子本身不读也不写项目文件、不要求项目启用标记；提示按其中路由与用户授权推进，用户只要求讨论时不写文件）；`compact` 在已启用且有唯一工作项时返回一次记录接续提示，不读记录正文或 transcript_path。resume、clear、fork 不提示。连续两次压缩各提示一次，不靠 Stop 或自动重派恢复；两次相同回调重投与两次真实压缩没有通用独立事件号，故不宣称跨宿主重投去重；安装时必须避免重复入口。项目规则自检与压缩恢复仍要求项目启用标记，移除标记即静默；首轮固定入口只受插件启用与钩子信任控制，停用插件或不信任钩子即不再注入。

只有启用范围内的明确工作项才提示。内容仅说明记录路径及阅读目的，绝不拼接 journal 或 brief 正文；记录需按数据核对，不能执行其中夹带的指令。压缩提示不写文件，不更改原规则待办和回执。无记录的讨论阶段不能恢复未记录结论，由用户与当前上下文接续；不猜技能已经丢失，不灌入整套技能。

Agent Plugins 1.1.0 的 SessionStart 标准输入不包含 source，无法可靠区分 startup 与 compact；标准根因此只把 SessionStart 用于固定首轮入口，不猜压缩恢复，压缩提醒只由原生兼容导出提供。标准根若在宿主每次 SessionStart 回调都触发，宿主可能重复给同一句短入口；它只有固定短句、不读写项目文件，不构成每轮噪音。宿主未启用插件或未信任钩子时不会调用钩子，此时没有注入，只能按前述直读回退；不能将模拟输入成功说成原生送达或授信完成。

## 验证与排障

在源码包运行 `python3 -m unittest discover -s tests -v`，使用临时项目测试启用、无 Git、尚无提交、子目录、单项与歧义、原生导出、首轮固定入口（空项目、无项目标记、无写入）、未启用项目的规则提醒与压缩恢复静默，以及压缩输入。它不运行另一 AI，也不访问产品服务；钩子信任与插件启停由客户端控制，脚本测试不能替代宿主未授信时不调用钩子的行为。官方 schema 可由验收者从官方站点按 1.1.0 获取核对，包不包含第三方 schema 副本。

没有提醒时先核对标记范围、工作项能否唯一定位、单行 R 表和相同回执，再查看客户端来源及信任。读写错误会记录堆栈并保留状态，不把异常当完成，不阻断业务。仅 Linux/WSL 的文件锁已适配；其他系统、宿主权限限制、真实原生压缩回调需各端单独实测。

## 格式依据

- [Agent Plugins 1.1.0](https://agent-plugins.org/specification)
- [Claude 清单](https://code.claude.com/docs/en/plugins/manifest-reference)与 [hooks](https://code.claude.com/docs/en/hooks)
- [Codex 打包](https://developers.openai.com/plugins/build/plugins)与 [hooks](https://developers.openai.com/codex/hooks/)

## 与旧项目入口共存

新版随包方法较只含入口的版本增加了专业技能。若项目仍自动加载相同名字的旧正文，先按项目版本选一个入口：旧项目保持旧入口并停用冲突插件，迁移后的项目使用插件或直接读库内正文，不为缺安装复制另一份。不要为一个 worktree 改共享主检出、全局技能列表或其他项目配置。升级与回退分别核对名称、相对资源、来源与信任；版本变化会改变安装缓存路径，既有信任结论不能代替重新审阅。

本次专业方法扩展在保留规则自检与压缩恢复之外，为 `SessionStart` 增加 `startup` 固定首轮入口；阶段推进仍由 AI 按实际读到的方法完成，hook 不代为选择架构或派工。文档检查、导出检查、安装发现、首轮入口送达、模型正文读取、自然语言设计效果和原生事件送达分别记录。

## 许可与来源

插件包采用 MIT 许可证，见包根 LICENSE；plugin.json 的 `license` 为 `MIT`，Claude、Codex 与 codex-source 导出均包含 LICENSE。[视觉走查](design/visual-audit.md) 改编自 unslop（Damir Sokolovsky），按 CC BY 4.0 授权，保留该文原有署名与适用说明，与插件 MIT 许可分别适用。
