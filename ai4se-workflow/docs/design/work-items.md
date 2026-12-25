# 工作记录

目标项目没有自己的工作记录规范时用。工作项是一项工作的过程记录：做了什么、为什么这样做、怎么验证的。每项工作一个目录，由 AI 维护，有版本库时随代码一起提交。流程见 [通用工作流默认](workflow.md)，可以直接抄的最小模板见 [最小工作记录](../../skills/discuss-design-or-build-software-features-and-systems/references/project-start.md)。

## 什么时候建

- 用户要求落地后，设计、调研、开发、排查、修复都建；只讨论时不建文件。以下三种不建：
  - 一次会话内做完、单一关注点的 `change`（缺陷修复、小功能），PR 描述或交付说明就是记录；跨会话的照常建。
  - 只读的调研和排查一次会话内答完、不落到改动的，直接回复。
  - 纯问答与用户当面确认的小改。
- 一个主题一个工作项。主题是能说出名字的一个目标；它的设计、实现、评审、返工都记在同一个工作项里，不按阶段另建。目标或负责人实质不同时才新建。
- 交付工作的主题是一个功能（项目有功能清单时取其中一项）：业务讨论、页面设计、应用与数据设计、接口、页面实现与验证在同一个工作项、同一个分支里完成，其间定期把主分支合进来。不按页面、接口或技术层拆成多个工作项；多个功能共用的底座（应用外壳、视觉体系、通用组件）才按技术面另建。
- 只留一份当前状态，不另写流水日志：流水里作废的结论会误导接手的人，要追溯时从提交历史还原。
- 有版本库时，一个工作项对应一个分支，分支名里有一段就是工作项的 id，如 `feat/2026-01-15-order-refund`；没有版本库不影响使用。

## 目录

```
docs/work/<YYYY-MM-DD>-<slug>/   # 项目已经在用 .agents/work/ 时放那里
├── work.json     # 必有：当前状态
├── record.md     # 收尾时由命令生成的一页工作记录，给人读，不手改
├── design.md     # 有方案要比较，或用户要看方案时：参考对照、画面、没选的方案、走查与依赖
├── research.md   # 做了选型或技术验证时：问题、候选、证据、建议
└── scratch/      # 截图、日志、原型与技术验证的代码，不提交
```

- 日期是工作项建立的日期，`slug` 用小写英文短语。没有对应内容的文件不建。
- 一个项目只用一处。全新的项目放在 docs/work 下，因为有的客户端沙箱不让命令写 `.agents/`。
- 业务、应用、数据、技术的设计直接写进架构文档，不在 `design.md` 里另写一份。
- 可以照着改的最小样例见[建立工作记录](../../skills/discuss-design-or-build-software-features-and-systems/references/project-start.md)，字段的完整定义见 [work.schema.json](../../skills/discuss-design-or-build-software-features-and-systems/references/work.schema.json)。

## work.json

存的是当前状态：变了就改对应字段，不留旧值，不追加；经过由提交历史保留。JSON 是给 AI 与脚本读的，不拿给人看。

| 字段 | 写什么 |
| ---- | ------ |
| `v`、`id`、`title` | 固定为 1；与目录名相同；一句话的主题 |
| `tier`、`status` | 档位（见[通用工作流默认](workflow.md)「档位」）；`active`、`paused`、`done`、`dropped` |
| `features`、`owner` | 功能地图条目的 id，没有功能地图的不写；负责的人，AI 不算 |
| `goal`、`not_doing` | 谁因此能做成什么，不写做法；明确不做的 |
| `acceptance` | 每条一句能判断的结果，用使用者看得见的话写；`result` 是 `todo`、`pass`、`fail`、`unverified`；`how` 是实际跑的命令或操作与看到的结果，`unverified` 写原因；`covers` 写证明了哪些文档条目 |
| `stages` | 每一步 `todo`、`doing`、`done`、`skipped`；`out` 是产出的文件；`skipped` 写 `why`；`user` 只在等用户同意或用户已同意时写 |
| `changes` | 这次动了四个视图的哪几条，规范、`AGENTS.md`、技能的改动不写，看 git：`planned` 还没写进文档，`written` 文档写了代码没做，`built` 两边一致，`removed` 文档与代码都已删，`later` 这次不做、已登记 |
| `batches` | 每批做什么、能证明它的最小检查、状态；回退提交不够时写 `undo`；检查通过才是 `done` |
| `decisions` | `user` 或 `agent` 定的。用户的写原话 `said`，转达来的没有原话，在 `why` 注明；AI 定的写 `why` 与 `instead`（另一种选择会怎样） |
| `allowed` | 用户批准过的不可逆动作：范围、怎么恢复、原话、日期、在哪里批准的。没有原话就是没有批准 |
| `questions` | 还在等用户回答的：2 至 4 个选项，推荐的放第一个；`blocks` 写不回答能不能继续。答完移进 `decisions` |
| `findings` | 诊断、走查、没有 PR 的评审发现的问题；写了 `cause` 就写 `sure`：`proven`、`inferred`、`guess` |
| `reviews`、`merges` | 每一轮评审的结论、评审者与出处；怎么合入的 |
| `gaps` | 没做的、没验证的、有风险的，按对使用者的影响写 |
| `facts` | 代码、文档与 git 里查不到，接手的人不知道就会做错的 |
| `try` | 从哪打开、用哪个账号（不写密码）、走哪几步 |
| `now` | `next` 按顺序，第一条就是接手后先做的，做完为空；`waiting` 写在等谁 |

- **条目的位置**只有两种写法：有编号的写 `business/order R6`，没有的写标题 `application/payment「失败重试」`。规则、接口与数据的定义只在长期文档里，这里用位置指过去，不抄内容。
- **`commit`**：被验证的改动已提交的写提交号；还没提交的不写、不编，提交后补上，合入时还没有的会被提醒。
- **`user`**：只有两个取值。`waiting` 在等同意，只用于不可逆动作和用户点名要先看的；`confirmed` 已同意，`said` 照抄原话，不概括。不写就是没有用户确认，汇报时列出。给用户看过什么不登记。
- **答应的事当场写。** 对话里答应用户的每一件，立刻写成一条 `acceptance`；不做的写进 `not_doing`。
- **步骤状态与用户的决定更新两次。** 写正式代码前、交付前各一次，对照对话逐条补齐 `stages` 与 `decisions`。
- 用户的原话只写真的说过的，不补造。

各档必须列出的 `stages`，没列等于 `todo`：

| 档位 | 必须列出 |
| ---- | -------- |
| `inquiry` | `research` |
| `change` | `build`、`verify`、`ship` |
| `feature`、`critical` | `business`、`application`、`data`、`technology`、`ui`、`plan`、`build`、`verify`、`ship` |

## 命令

```bash
python3 <本包目录>/hooks/work.py check [id]    # 不合结构处，与结束前要处理的几件事
python3 <本包目录>/hooks/work.py resume [id]   # 接手时要知道的
python3 <本包目录>/hooks/work.py pr [id]       # PR 描述
python3 <本包目录>/hooks/work.py record [id]   # 一页工作记录；完成或放弃后同时写进 record.md
python3 <本包目录>/hooks/work.py show <业务域>    # 一屏看一个业务域：规则、验收标注、代定、待确认、缺口
python3 <本包目录>/hooks/work.py audit <起> <止>  # 这段日期里全部工作项的经过与异常；加 --json 是完整数据
```

后两个只列事实，不下结论：

- `show` 的数字从业务文档的固定部分算出：「业务规则」表的编号、「决定」表里写着「代定」而没有写用户确认的行、「待确认」的条目。同一条规则被几个用例标注只算一次；没有标注不等于没有测试。没读到的写明没有读，不写 0：标注要在 git 仓库里读，功能地图要 Python 3.11 以上。
- `audit` 的经过只来自提交历史，没有提交过的变化看不到。只有旧格式记录的工作项，读得到标题、档位与状态，其余写没有记录，不算异常。PR 只认带标准合并信息的（`Merge pull request #…`），其他方式合入的不在内。状态与异常按运行时的记录核对，不是截止那天的样子。
- 异常有五种：完成后又重开、没有评审就合入、评审与作者是同一个模型、critical 档没有批准记录、证据过期。证据过期只查当前分支上还在做的工作项；合入后不再核对，合入前由 `check` 查。没有 AI 署名的提交只计总数，因为人写的提交本来就没有。

`id` 省略时用对得上当前分支的，或唯一进行中的。

## 提交与收尾

- 这些时候提交 `work.json`：开工、写正式代码前、一条验收有了结果（失败也算）、交付前、一轮评审结束、合入。先失败后通过的是两次提交。工作记录里的「经过」只从这些提交得出，没提交过的写「没有提交历史」。用户没有允许提交的不提交，`work.json` 照样更新。
- 接续：先运行 `resume`，再看分支的提交与实际文件；不一致时以实际和用户最新的话为准，改掉对应字段。
- 收尾：验收逐条有结果，`changes` 都是 `built`、`removed` 或 `later`，`now.next` 清空，`status` 改为 `done` 或 `dropped`；`check` 没有要处理的之后运行 `record`。
- 设计先合入、实现在后时，文档领先于代码的部分由 `changes` 里的 `written` 记着；工作项没有收尾，就表示还有条目没有实现。
