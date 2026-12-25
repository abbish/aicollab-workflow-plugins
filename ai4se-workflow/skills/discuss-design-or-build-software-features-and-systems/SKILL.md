---
name: discuss-design-or-build-software-features-and-systems
description: "开始、接续或收尾一项工作，也是不知道从哪开始时的入口：弄清目标与授权，建立或续用工作记录，判定轻重，选下一步用哪个技能并一直推进到交付。收到设计、调研、开发、排查、修复的请求而本次会话还没有确认过工作记录时先用它；用户只有一个想法，或说「我想做一个…」「帮我加…」「改一下…」「接着上次的做」「收个尾」时也是。"
---

# 工作项

先按[项目上下文与共用方法](../../docs/design/context.md)解析输入和命令；已有项目约定优先，空项目用随包方法，缺资源明确说明。

让每项工作有清楚的目标与验收、合适的流程轻重、另一个 AI 能接着做的记录。用户只说业务上要什么，不需要知道技能名、阶段名或准备模板。记录的字段见[工作记录](../../docs/design/work-items.md)，档位、代定与可以停下来的情况见[通用工作流默认](../../docs/design/workflow.md)；这里讲怎么用它们。

## 开始

1. 分清只讨论还是要动手。只讨论、比较或解释的在回复里交付，不写文件。话说得含糊时先给一个可判断的建议，只问用户才知道的（[写给人看的内容](../../docs/design/communication.md)「提问」）。
2. 看要不要建（[工作记录](../../docs/design/work-items.md)「什么时候建」）：用户当面确认的小改、一次会话内做完的单一关注点 `change`、一次会话内答完的只读调研都不建，直接做，记录写在 PR 描述或回复里。
3. 有同一主题的工作项就续用；只是阶段不同（设计完了开始实现、验收后返工）不新建。没有就在写设计和代码之前按[建立工作记录](references/project-start.md)建 `work.json`，开了分支时分支名里有一段就是它的 id。
4. 目标写要达成的结果与原因，不写做法；验收逐条写成能判断的句子，有行为变化时至少有一条异常情况。请求笼统（「做一个 X」）时，验收按能完成核心目的的最小版本写，想到而没放进来的写进 `not_doing`。
5. 判定档位：

| 问题 | 档位 |
| ---- | ---- |
| 只读，不改任何文件（记录除外） | `inquiry` |
| 一个关注点，设计文档里的规则不变 | `change` |
| 新系统、新功能，或要新增、修改业务与应用设计里的规则 | `feature` |
| 难以逆转（只看[通用工作流默认](../../docs/design/workflow.md)「档位」列出的那几类） | `critical` |

   `change` 与 `feature` 之间拿不准时按 `change` 开始；拿不准是否 `critical` 时取 `feature`，在 `gaps` 标「可能是 critical」。从零做一个小工具也是 `feature`，设计可以很短。做的过程中发现定低了，改 `tier` 并补上缺的阶段。
6. 区分三种信息：用户明确说的写成 `by: user` 的 `decisions`；文档规定的写出处；自己的理解与代定写成 `by: agent`，带理由与另一种选择，合入时进代定清单。不把自己的理解写成用户的要求。对话里答应用户的事，当场写成一条 `acceptance`。

用户已要求落地的，开始之后就往下做，不等他确认记录，也不以写好下一步结束；主人点名要先看的主题除外（[通用工作流默认](../../docs/design/workflow.md)「代定与人的关卡」）。

## 选下一步

| 当前要做的 | 用 |
| ---------- | -- |
| 弄清一个技术问题，或在几个方案里选 | [flow-research](../flow-research/SKILL.md) |
| 弄清一个故障或异常的原因 | [qa-diagnose](../qa-diagnose/SKILL.md) |
| 一个新系统或功能开始设计，或要知道它依赖什么、先做什么 | [arch-platform](../arch-platform/SKILL.md) |
| 讨论或设计业务 | [arch-business](../arch-business/SKILL.md) |
| 需要决定界面内容、布局或操作路径 | [arch-ui](../arch-ui/SKILL.md) |
| 业务模型已经定下 | [arch-application](../arch-application/SKILL.md)，之后按需 [arch-data](../arch-data/SKILL.md)、[arch-technology](../arch-technology/SKILL.md)（没有新的实体、组件或部署变化时跳过） |
| 设计已定，要落到代码 | [flow-plan](../flow-plan/SKILL.md)（`feature`、`critical`），或直接 [flow-implement](../flow-implement/SKILL.md)（`change`） |
| 修缺陷，要决定留下什么回归保护 | [qa-regression](../qa-regression/SKILL.md) |
| 看产品界面是否易懂易用、视觉是否合适 | [qa-ux](../qa-ux/SKILL.md) |
| 实现完成，作者确认结果成立 | [qa-verify](../qa-verify/SKILL.md) |
| 独立会话按业务规则、场景和页面路径验收模块 | [qa-acceptance](../qa-acceptance/SKILL.md) |
| 要合入主分支、提交 PR、处理审查意见，或交付本地成果 | [flow-ship](../flow-ship/SKILL.md) |

一次只进入一个阶段；阶段的产出不成立时回到上一个阶段，不在当前阶段里硬补。设计阶段由你推进，调研、建模、走查都自己做完。技术验证只为回答设计里一个说得出名字的决定。

**设计做够了才写正式代码。** 写之前自问：哪一处要是错了，数据结构或主流程就得重做？每一处都要有依据，错了也好改的直接往下做。常漏的是对象靠什么区分、以后会怎么变。用户可能没有经验，说不出缺什么，把缺的找出来是你的事：

| 拿不准的是 | 怎么弄清 |
| ---------- | -------- |
| 用户真正要解决什么 | 问他现在怎么做、最头疼什么；用真实数据把主场景从头走一遍 |
| 这样呈现对不对 | 能点的原型或示意图，让他对着具体的东西说 |
| 技术上行不行 | 技术验证（[flow-research](../flow-research/SKILL.md)） |

原型与技术验证是设计的手段，不算开始实现，代码只放工作项的 `scratch/`，结论写回设计；要转成正式代码的，按正式代码重新过一遍。用户不在或没有回应时，用场景与原型自己核对，仍没有依据又影响大的列为代定，说明错了要返工什么。

弄清的结果写成业务文档里带编号的规则（R1、R2……），一条一句、能判定对错，再小的应用也写；证明它的测试写上这个编号，规则变了才找得到要跟着改的代码与测试。

**写正式代码前、交付前各更新一次 `work.json`**：各步骤的状态，和到此为止用户定下的每一件事（`decisions`，照抄原话）。对照对话逐条补齐，别只记最后一件。

## 接续

先运行 `python3 <本包目录>/hooks/work.py resume` 或读 `work.json`，再看分支的提交记录与未提交的改动，重读这一步的技能。核对目标是否仍然有效、`now.next` 与实际是否一致、有没有等人处理的事。记录与实际不一致时，以代码和用户最新的话为准，改掉对应字段再继续。

## 中途来了新的要求

动手前先对照 `work.json`：属于当前目标的补进 `acceptance`，档位会变时改 `tier`；是另一个目标的另建工作项，或经用户同意并入。要改一类页面或一类接口共同的做法（如所有表单怎样提示保存失败）是设计，不是一处修补：先改规则的出处。

## 停下来问人

只在[通用工作流默认](../../docs/design/workflow.md)「可以停下来问人的情况」所列的情形下停。停之前写进 `questions` 与 `now.waiting`：需要谁决定什么、有哪几个选择与各自的后果，推荐的放第一个。不把可以自己查到的事实拿去问人。

收到漏步提醒时按它指的地方核对一次：确实漏了就补上，不需要就标 `skipped` 写理由继续，不重做已完成的内容。

## 收尾

收尾在最后一次合入之前做，随它一起合入。

1. 对照验收逐条确认，每条有证据；没有达成的写明原因。
2. `changes` 逐条标明 `built`、`removed` 或 `later`。项目有功能地图时，把新增的接口点认领进去，推迟的核心范围登记在它的 `gaps`。
3. 改到的模块出现了[边界复审](../arch-application/references/boundary-review.md)列出的信号时登记下来。
4. 同一类问题出现第二次时，提出把它变成规则、检查或技能的修改（[agent-instructions](../agent-instructions/SKILL.md)、[qa-regression](../qa-regression/SKILL.md)、[agent-skill-authoring](../agent-skill-authoring/SKILL.md)）。
5. `status` 改为 `done`，`now.next` 清空，运行 `python3 <本包目录>/hooks/work.py check <id>` 与 `record <id>`；放弃时改为 `dropped`。审查要求修改时改回 `active`，修完再收尾。
