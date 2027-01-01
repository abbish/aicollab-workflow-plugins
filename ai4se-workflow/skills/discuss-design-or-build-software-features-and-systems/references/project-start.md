# 建立工作记录

用户要求落地、又没有可复用的记录时，由 AI 建；只讨论不建。不要求用户初始化 Git、运行脚手架或准备模板。

```text
docs/work/<日期>-<主题>/
├── work.json        # 必有：当前状态，直接改写，不追加
├── design.md        # 定范围、有方案要比较，或用户要看方案时
└── research.md      # 做了选型或技术验证时
docs/architecture/
├── business/<域>.md # 业务模型与规则，规则原文只在这里
└── application/、data/、technology/、ui/   # 只建这次涉及的
```

项目里已经有 `.agents/work/` 的记录时放那里，一个项目只用一处。目录名就是 `id`；开了分支时，分支名里有一段就是它（如 `feat/2026-01-15-expense-book`），别的会话与提醒靠它对上当前工作。

## work.json 样例

照着改就能用。没有内容的可选字段不写；`v`、`id`、`title`、`tier`、`status`、`goal`、`acceptance`、`stages`、`now` 必有。

```json
{
  "v": 1,
  "id": "2026-01-15-expense-book",
  "title": "本机记账小工具",
  "tier": "feature",
  "status": "active",
  "goal": "一个人能随手记下支出，随时知道这个月花了多少",
  "not_doing": [
    { "what": "导入银行账单", "said": "导入先不用，我手记就行" }
  ],
  "acceptance": [
    { "what": "记两笔 12.50 和 7.30，合计显示 19.80，重启后还在", "covers": ["business/expense R1"], "result": "todo" },
    { "what": "金额填 0 或负数时不保存，并说明原因", "covers": ["business/expense R2"], "result": "todo" }
  ],
  "stages": [
    { "name": "business", "state": "done", "out": ["docs/architecture/business/expense.md"] },
    { "name": "scope", "state": "done", "out": ["docs/work/2026-01-15-expense-book/design.md"], "user": "confirmed", "said": "就按你推荐的，导入先不用，我手记就行" },
    { "name": "application", "state": "skipped", "why": "只有一个模块" },
    { "name": "data", "state": "todo" },
    { "name": "technology", "state": "todo" },
    { "name": "ui", "state": "todo" },
    { "name": "plan", "state": "todo" },
    { "name": "build", "state": "todo" },
    { "name": "verify", "state": "todo" },
    { "name": "ship", "state": "todo" }
  ],
  "changes": [
    { "at": "business/expense R1", "what": "合计按分计算", "state": "written" }
  ],
  "decisions": [
    { "by": "user", "date": "2026-01-15", "what": "删错了要能找回来", "said": "删了最好能撤销" },
    { "by": "agent", "date": "2026-01-15", "what": "数据存在本机一个文件里", "why": "一个人用，备份就是复制文件", "instead": "存浏览器：清缓存就没了" }
  ],
  "now": { "next": ["定下一笔支出存哪些字段", "先做通记一笔并看到合计", "补上删除后撤销"] }
}
```

写完运行 `python3 <本包目录>/hooks/work.py check <id>`，它会指出哪个字段不对、应该是什么；少见的字段（`allowed`、`questions`、`findings`、`batches`、`reviews`、`merges`、`gaps`、`facts`、`try`、`owner`）在用到时查[工作记录](../../../docs/design/work-items.md)。

## 容易写错的

- **答应的事当场写。** 对话里答应用户的每一件，立刻写成一条 `acceptance`；他同意不做的写进 `not_doing`，`said` 照抄原话。你觉得可以不做的是提议，先问；没选的技术做法写进 `decisions`。只留在对话里的，压缩之后就没有了。
- `result` 只写真的发生过的：`pass` 要有 `how`（跑了什么、看到什么）；没跑、只跑了一部分、用替身跑的写 `unverified` 和原因。改动已提交的写 `commit`，没提交的不写，不编。
- `stages`：`change` 只列 `build`、`verify`、`ship`；`inquiry` 只列 `research`；`feature` 与 `critical` 十步都列，不需要的写 `skipped` 和 `why`。`done` 的 `out` 指向真实存在的文件。
- `scope` 是用户定的这次做到哪，`done` 一定有他的原话。只有三种情况写 `skipped` 和 `why`：没有使用者能感到的取舍（纯技术底座），范围由人转达、拿不到原话，或记录建得比这一步早。它会列在 PR 里。
- `user` 只在两种时候写：`waiting` 在等用户同意；`confirmed` 用户已同意，`said` 照抄他的原话，不概括。其余不写，就是没有用户确认。
- 用户的原话只写真的说过的。AI 定的写 `why` 与 `instead`。
- 规则、接口与数据的定义只写在架构文档里，`changes` 与 `covers` 用位置指过去：有编号的写 `business/expense R1`，没有的写标题 `application/modules「依赖」`。
- 测试的名字或注释里写它证明的规则编号，如 `expense R2`，规则变了能找到要跟着改的测试。

## 业务规则

规则表写在业务文档的「业务规则」一节，两列，每条一行，编号不拆、删除后不复用：

```markdown
| 编号 | 规则 |
| --- | --- |
| R1 | [对谁、在什么条件下，允许或必须发生什么] |
```

规则表不是完整的业务设计：角色、对象、状态、场景的写法见[业务架构写法](../../../docs/design/business.md)。

## 接着做与收尾

- 当前状态变了就改对应字段，不留旧值；经过由提交历史保留。写正式代码前、一条验收有了结果、交付前更新，有 Git 且用户允许提交时一并提交。
- 压缩或换会话后，先运行 `work.py resume` 或读 `work.json`，对照实际文件，从 `now.next` 第一条继续。
- 写不进文件时说明原因，在回复里交付同样的内容，不改权限，不另建第二份。
- 收尾：验收逐条有结果，`status` 改为 `done`，`now.next` 清空，运行 `work.py check <id>` 与 `work.py record <id>`；后者生成给人读的 `record.md`。
