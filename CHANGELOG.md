# 更新日志

本文件记录使用者能看到的变化，格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)。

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

[0.4.0-rc.16]: https://github.com/abbish/aicollab-workflow-plugins/compare/v0.4.0-rc.15...v0.4.0-rc.16
[0.4.0-rc.15]: https://github.com/abbish/aicollab-workflow-plugins/compare/v0.4.0-rc.14...v0.4.0-rc.15
[0.4.0-rc.14]: https://github.com/abbish/aicollab-workflow-plugins/tree/v0.4.0-rc.14
