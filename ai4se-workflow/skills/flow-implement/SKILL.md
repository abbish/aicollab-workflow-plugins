---
name: flow-implement
description: "执行一个准备好的实现批次：按 plan.md 的当前批次或 brief.md 的目标修改代码、配置、迁移与文档，跑检查，提交并写 journal。用户说「开始实现」「做下一批」「把这个改了」「修这个缺陷」「CI 挂了修一下」时用。"
---

# 实现

先按[项目上下文与共用方法](../../docs/design/context.md)解析输入和命令；已有项目约定优先，空项目用随包方法，缺资源明确说明。只讨论不落盘，已有授权不重复确认。

方法入口：先读本页「开始前」与「做一个批次」，再按改动用对应的 build-* 技能；失败与停点按本页「失败时」与[通用工作流默认](../../docs/design/workflow.md)「可以停下来问人的情况」「文档与开发同步」。只读当前批次需要的参考。

把一个准备好的批次变成一次可以验证、可以回退的提交。实现中只在已定的路线之内选最小的做法；路线本身不成立时停下来回去改，不在代码里另走一条。

## 何时用

- `plan.md` 里有可以执行的下一个批次（`feature`、`critical`）。
- `change` 档的工作：没有计划，`brief.md` 的目标与验收就是批次。
- 修复评审或 PR 审查提出的问题（PR 的审查意见由 [flow-ship](../flow-ship/SKILL.md) 领，修的做法在这里）。

## 开始前

- 在工作项的分支或隔离工作区上，不在项目默认主干或受保护分支上直接改。
- 计划写完之后代码可能已经变了：重读要改的位置，不照着计划里的描述下手。
- 批次要说得清目标、不做什么、改哪里、遵守哪些文档条目、怎么验证；说不清就回 [flow-plan](../flow-plan/SKILL.md)，`change` 档回 [flow-work-item](../flow-work-item/SKILL.md) 把目标与验收写清。
- `change` 档做到一半发现要改设计文档里的规则，是档位定低了：回 [flow-work-item](../flow-work-item/SKILL.md) 改档位并补上缺的阶段。
- 评审要求修改后回到这里：先读 PR 评论（没有 PR 的评审读 `review.md`）里未关闭的意见。
- `change` 档由诊断而来：读 journal 最近一条 `diagnosis`，把复现办法写成 `brief.md` 的一条验收。

## 按技术面选方法

一个批次常常跨几个面，按实际改到的选，不相关的不读：

| 改到的 | 用 |
| ------ | -- |
| Python 业务模块：领域模型、用例、仓储与表定义、接口、订阅 | [build-python-module](../build-python-module/SKILL.md) |
| 迁移脚本（表定义先在模块里改好） | [build-migration](../build-migration/SKILL.md) |
| 已有使用方的 HTTP 接口、事件或 Protobuf 协议的结构 | [build-contract](../build-contract/SKILL.md) |
| 前端与 BFF | 交互未定时用 [arch-ui](../arch-ui/SKILL.md) 比较方案，用 [build-web](../build-web/SKILL.md) 实现，把可复走的入口和数据交给 [qa-ux](../qa-ux/SKILL.md)，按 [通用工作流默认](../../docs/design/workflow.md)「有界面的工作」走查 |
| Go 组件：执行进程、命令行客户端、钩子命令行、模型网关 | [build-edge](../build-edge/SKILL.md) |
| 产品原型（只在用户要求时改） | 目标项目的原型约定 |
| 提示词、平台工具的描述、技能的内容 | 先用 [agent-prompt-design](../agent-prompt-design/SKILL.md)、[agent-tool-design](../agent-tool-design/SKILL.md) 或 [agent-skill-authoring](../agent-skill-authoring/SKILL.md) |
| 脚本、`justfile`、CI 与部署文件 | 没有专门的 `build-` skill，按所在目录的 `AGENTS.md` 与 `docs/` 的规则 |

## 做一个批次

- 领域逻辑和缺陷修复先有一个因为预期原因失败的检查，再改代码：没见过失败的测试，不知道它是不是在检查这个行为。修缺陷留下的测试放在哪一层用 [qa-regression](../qa-regression/SKILL.md) 判断；文案、纯删除这类无法重现的改动说明理由后直接改。
- 改动波及的调用方、类型、配置、测试与文档同一批改完（根 `AGENTS.md`「技术约束」）；读写方靠搜索找全，不凭记忆或计划的清单，不留「下一批再对齐」。修缺陷在共用的代码里修根因，不在某个调用方处绕过。
- 只做这一批。计划没写到的局部细节自己定，记进 journal；看到别处的问题记进 journal 或提给用户；用户中途提出新的要求，先按 [flow-work-item](../flow-work-item/SKILL.md)「恢复、变更与失败」判定。
- 新增的代码、参数与配置，删掉之后验收仍然满足的就不留（根 `AGENTS.md`「非必要不加」）。根 `AGENTS.md` 已要求的共用（同一段逻辑第二处要用时移到共用的位置）直接做，记进计划与 journal；计划外要改模块的 `public`、跨模块依赖，或新增配置项、兼容分支时停下，回 [flow-plan](../flow-plan/SKILL.md)。
- 不为了让检查通过而加兜底的异常捕获、静默回退或新旧并存的分支；新旧共存与发布策略按目标项目实际约定。
- 受影响的文档同批同步（[通用工作流默认](../../docs/design/workflow.md)「文档与开发同步」）。
- 提交里没有调试输出、敏感信息和 `scratch/` 里的文件。

## 检查

批次是否做对，看计划里写的那条最窄的验证（目标项目对应语言的单测入口；没有现成命令时用项目可用的最小验证）；改动相关的测试文件与所在区的静态检查说明没有破坏已有约束。全量检查留给合入或交付前，按目标项目的改动检查命令执行（[通用工作流默认](../../docs/design/workflow.md)「合入 main」）。

## 现实与计划或文档不符

计划选的落地方式做不下去，文档的规则按字面实现不了或互相矛盾，要实现的内容还在「待确认」里，验收所指的对象已经不存在：停止编码，按 [通用工作流默认](../../docs/design/workflow.md)「文档与开发同步」分流。

| 不符在哪一层 | 回到 |
| ------------ | ---- |
| 批次的拆法、位置、顺序 | [flow-plan](../flow-plan/SKILL.md)，更新 `plan.md` 后再继续 |
| 设计文档的规则、业务规则不明 | 对应的 `arch-` skill，代定后列进代定清单；要不要写 ADR 按分流表 |
| 不可逆动作、`critical` 越出授权、要停的「待确认」 | 停下来问人（[通用工作流默认](../../docs/design/workflow.md)「可以停下来问人的情况」） |

不在代码里改路线，也不用「测试通过了」掩盖路线变了。写了一半的改动原样留着并在 journal 里说明。

## 失败时

- 测试失败按 [qa-verify](../qa-verify/SKILL.md)「测试变红时」分类，不为通过而改弱断言、跳过或删除测试。
- 原因不清楚时用 [qa-diagnose](../qa-diagnose/SKILL.md)，不靠连续尝试；连续修两次仍然失败时按 [通用工作流默认](../../docs/design/workflow.md)「可以停下来问人的情况」停下，journal 写现象、试过什么、各自的结果。

## 提交与记录

- 最窄验证、相关的测试文件与所在区的静态检查通过后才提交；一个批次一个提交，提交信息按 [通用工作流默认](../../docs/design/workflow.md)「提交信息」（Conventional Commits）写清这一批的目标。
- 每批追加一条 journal（格式按目标项目 work-items 规范或[通用工作流默认](../../docs/design/workflow.md)「记录与接续」）：做了什么、自己定的细节、实际跑的命令与结果、没有验证的范围、下一步；更新 `plan.md` 批次表里的状态。
- 接着做下一批，不逐批询问；只在[通用工作流默认](../../docs/design/workflow.md)「可以停下来问人的情况」列出的情况下停。
- 会话要在批次中间结束时，journal 写清做到哪、哪些改动还没提交。

全部批次做完后用 [qa-verify](../qa-verify/SKILL.md) 对照验收，再用 [flow-ship](../flow-ship/SKILL.md)。

批次完成时，diff 与批次的目标对得上，没有范围漂移。
