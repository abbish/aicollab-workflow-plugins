---
name: flow-implement
description: "执行一个准备好的实现批次：按 work.json 的当前批次或目标修改代码、配置、迁移与文档，跑检查，提交并更新 work.json。用户说「开始实现」「做下一批」「把这个改了」「修这个缺陷」「CI 挂了修一下」时用。"
---

# 实现

把一个批次变成一次可以验证、可以回退的提交。在已定的路线内选最小的做法；路线本身不成立，停下来回去改，不在代码里另走一条。

项目已有的约定优先；路径、命令与缺少约定时的默认见[项目上下文](../../docs/design/context.md)。

`change` 档没有计划，`work.json` 的 `goal` 与 `acceptance` 就是批次；没有工作记录的，以用户的请求为准。由诊断而来的，把复现办法写成一条验收。

| 改到的 | 用 |
| ------ | -- |
| 后端业务模块 | [build-backend-module](../build-backend-module/SKILL.md) |
| 数据库结构与已有数据 | [build-migration](../build-migration/SKILL.md) |
| 已有使用方的接口、事件或协议 | [build-contract](../build-contract/SKILL.md) |
| 前端 | [build-web](../build-web/SKILL.md)；交互没定先用 [arch-ui](../arch-ui/SKILL.md) |
| 在用户机器或不受信环境里运行的程序 | [build-edge](../build-edge/SKILL.md) |
| 提示词、给模型的工具、技能 | [agent-prompt-design](../agent-prompt-design/SKILL.md)、[agent-tool-design](../agent-tool-design/SKILL.md)、[agent-skill-authoring](../agent-skill-authoring/SKILL.md) |

## 怎么做一个批次

1. 先读要改的真实代码，计划写完之后它可能变了。读写它的地方靠搜索找全。
2. 规则与缺陷先有一个因预期原因变红的测试，再写让它变绿的最少代码，然后整理。文案、纯删除这类说明理由后直接改。
3. 有并发、重试、授权或状态变化时，写代码前用状态转移表或判定表列全组合：先后、中途失败、响应丢失后重发、途中权限变了。能删掉一个机制让某些组合不再出现，比逐个处理好。
4. 波及的调用方、测试、配置与文档同一批改完。最小检查、相关测试与静态检查通过后提交（用户没有允许提交的不提交），更新 `work.json`，接着做下一批，不逐批询问。

小步走：每一步都停在能运行的状态。顺手看到的别的问题记下来，不混进这一批。

## 强模型在这里仍会犯的错

- **修在症状处。** 在某个调用方加判断绕过去，别的调用方照样坏。沿数据往上找到第一处错的地方。
- **为想象的情况写代码。** 不会发生的分支、没人用的参数、「以防万一」的兜底，都是要维护的负担，还会盖住真错误。
- **照旁边的写法抄一份。** 第二处要用时先移到共用的位置。
- **测试变绿就当完成。** 还要看它是不是因为正确的原因变绿。
- **悄悄换了路线。** 计划外要改公开接口、跨模块依赖或加配置项时，停下回 [flow-plan](../flow-plan/SKILL.md)。

## 走不下去时

规则缺失、矛盾或实现不了，数据结构或主流程错了：回对应的 `arch-` 技能，不在代码里补。原因不清楚用 [qa-diagnose](../qa-diagnose/SKILL.md)；同一问题修两次仍失败就停，写下现象与试过什么。不可逆动作与超出授权的，按[通用工作流默认](../../docs/design/workflow.md)「可以停下来问人的情况」。会话中途结束时在 `now` 写清做到哪、哪些没提交。

全部做完用 [qa-verify](../qa-verify/SKILL.md) 对照验收，再用 [flow-ship](../flow-ship/SKILL.md) 交付。
