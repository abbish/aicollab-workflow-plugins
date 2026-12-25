---
name: flow-implement
description: "执行一个准备好的实现批次：按 work.json 的当前批次或目标修改代码、配置、迁移与文档，跑检查，提交并更新 work.json。用户说「开始实现」「做下一批」「把这个改了」「修这个缺陷」「CI 挂了修一下」时用。"
---

# 实现

先按[项目上下文与共用方法](../../docs/design/context.md)解析输入和命令；已有项目约定优先，空项目用随包方法，缺资源明确说明。只讨论不落盘，已有授权不重复确认。

把一个批次变成一次可以验证、可以回退的提交。在已定的路线之内选最小的做法；路线本身不成立就停下来回去改，不在代码里另走一条。`change` 档没有计划，`work.json` 的 `goal` 与 `acceptance` 就是批次；没有工作项的，以用户的请求为准。由诊断而来的，把复现办法写成一条验收。

## 按技术面选方法

| 改到的 | 用 |
| ------ | -- |
| Python 业务模块 | [build-python-module](../build-python-module/SKILL.md) |
| 迁移脚本（表定义先在模块里改好） | [build-migration](../build-migration/SKILL.md) |
| 已有使用方的接口、事件或协议的结构 | [build-contract](../build-contract/SKILL.md) |
| 前端与 BFF | [build-web](../build-web/SKILL.md)；交互未定时先用 [arch-ui](../arch-ui/SKILL.md)，做完按[通用工作流默认](../../docs/design/workflow.md)「有界面的工作」走查 |
| 在用户机器或执行环境里运行的程序 | [build-edge](../build-edge/SKILL.md) |
| 提示词、平台工具的描述、技能的内容 | 先用 [agent-prompt-design](../agent-prompt-design/SKILL.md)、[agent-tool-design](../agent-tool-design/SKILL.md) 或 [agent-skill-authoring](../agent-skill-authoring/SKILL.md) |

## 做一个批次

- 先读要改的真实代码；计划写完之后它可能已经变了。读写方靠搜索找全，波及的调用方、测试、配置与文档同一批改完。
- 领域逻辑与缺陷修复先有一个因预期原因变红的测试。缺陷修根因，不在某个调用方处绕过。文案、纯删除这类无法重现的说明理由后直接改。
- 涉及并发、重试、授权或状态变化时，写代码之前用状态转移表或判定表列全组合：先后、中途失败、响应丢失后重发、重放、权限或状态在途中变化，各自的结果是什么。能删掉一个机制让某些组合不再出现，比逐个处理好。测试对着这张表写。表里的业务规则写进架构文档，其余写进 `design.md` 或 PR 描述。
- 只做这一批。局部细节自己定，使用者会感觉到的记进 `decisions`；计划外要改模块对外的门面、跨模块依赖，或新增配置项、兼容分支时停下，回 [flow-plan](../flow-plan/SKILL.md)。

最窄验证、相关测试与所在区的静态检查通过后提交，一个批次一个提交，同时更新 `work.json`（`batches`、`changes`、`acceptance`、`now`），接着做下一批，不逐批询问。全量留给合入前的检查。没有提交授权时不提交，照样更新 `work.json`。会话在批次中间结束时，`now` 写清做到哪、哪些还没提交。

全部做完后用 [qa-verify](../qa-verify/SKILL.md) 对照验收，再用 [flow-ship](../flow-ship/SKILL.md)。

## 走不下去时

| 情况 | 去哪 |
| ---- | ---- |
| 批次的拆法、位置、顺序不对 | [flow-plan](../flow-plan/SKILL.md)，改了 `batches` 再继续 |
| 设计文档的规则缺失、矛盾或实现不了；数据结构或主流程错了，不在代码里补；`change` 做到一半发现要改规则 | 对应的 `arch-` skill（[通用工作流默认](../../docs/design/workflow.md)「文档与开发同步」），档位随之提高 |
| 不可逆动作、超出 `critical` 的授权、要停的「待确认」 | 停下来问人（[通用工作流默认](../../docs/design/workflow.md)「可以停下来问人的情况」） |
| 失败的原因不清楚 | [qa-diagnose](../qa-diagnose/SKILL.md)；连续修两次仍失败就停下，`findings` 写现象、试过什么与结果 |

「测试通过了」不能掩盖路线变了；写了一半的改动原样留着，在 `now` 里说明。
