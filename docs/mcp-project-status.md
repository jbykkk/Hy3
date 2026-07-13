# Hy3 Code Review MCP Server 项目状态

> 最后更新：2026-07-13
>
> 当前阶段：核心实现、客户端模板与安装验证完成，等待真实 Hy3 API 和两个 MCP 客户端实测

## 当前结论

项目已在个人 fork 的 `feat/hy3-code-review-mcp` 功能分支上完成第一个可运行闭环：Python 包可以安装，stdio MCP Server 可以启动，4 个代码评审工具能够被 MCP 客户端发现，并能通过可替换的 Hy3 分析客户端完成端到端调用。

截至本次收工，不依赖外部账号、真实凭据和人工 GUI 的工程工作已经完成。后续有效推进需要活动方提供 Hy3 API，或由用户安装并登录两个 MCP 客户端。

当前验证使用 Mock Hy3 响应，尚未使用真实 Hy3 API，也尚未在 Cursor、CodeBuddy / WorkBuddy 或 Cline 中配置和调用。因此，核心代码已具备继续集成的基础，但活动验收尚未完成。

完整路线见 [`mcp-implementation-plan.md`](./mcp-implementation-plan.md)。

## 当前最重要的进展

### 已完成

- 新增根目录 `AGENTS.md`，固化文档维护、沟通、实现和工作区保护要求。
- 新增根目录 `HANDOFF.md`，记录能够支持新对话或上下文压缩快速接手的当前快照。
- 创建并切换到 `feat/hy3-code-review-mcp` 功能分支。
- 新增独立的 `mcp_server/` Python 包和控制台命令 `hy3-code-review-mcp`。
- 锁定 MCP Python SDK 稳定 1.x 版本范围：`mcp>=1.27,<2`。
- 实现环境变量配置，API Key、Base URL、模型名、推理模式、超时、diff 大小和工作区均可配置。
- 实现 OpenAI 兼容 Hy3 异步客户端，包含超时、连接、HTTP 状态和空响应处理。
- 实现只读 Git 数据层，支持：
  - 工作区未暂存 diff；
  - 暂存区 diff；
  - Git 引用之间的 diff；
  - 调用方直接提供的 unified diff。
- 实现工作区路径边界、危险 Git 引用、diff 大小限制和常见敏感文件 diff 省略。
- 实现 4 个 MCP 工具：
  - `review_git_diff`
  - `explain_code_changes`
  - `suggest_test_cases`
  - `generate_pr_summary`
- 为每种任务实现独立 Prompt，并把 diff 标记为不可信数据，降低代码注释或字符串中的提示注入影响。
- 完成配置、Git、敏感文件过滤、Prompt/服务、Hy3 请求参数、工具调用和真实 stdio 工具发现测试。
- 通过 `uv pip install` 安装当前项目及开发依赖。
- 新增 Cursor 项目级 `.cursor/mcp.json` 模板。
- 新增 CodeBuddy 项目级 `.mcp.json` 模板和 `codebuddy mcp add-json --scope project` 命令。
- 新增固定安全缺陷 Demo diff，供真实客户端调用和录屏复用。
- 增加 `--help`、`--version` 和不输出 API Key 的 `--check-config` 命令。
- 完善 MCP Server README，并在根中英文 README 增加入口。
- 新增独立真实 API 冒烟命令 `hy3-code-review-smoke-test`，无需安装 MCP 客户端即可验证 Hy3。
- 新增 `docs/mcp-user-actions.md`，将必须由用户完成的 API、客户端和录屏步骤独立整理。
- live 客户端配置 `.cursor/mcp.json` 与 `.mcp.json` 已加入 Git ignore，只提交无凭据模板。

### 验证结果

- pytest：`29 passed`。
- Ruff：全部检查通过。
- Python `compileall`：通过。
- stdio 集成测试：实际启动 Server 子进程，完成 MCP 初始化并发现全部 4 个工具。
- Mock 端到端测试：工具调用可以经过 diff 处理、Prompt 构建和分析接口返回 MCP `TextContent`。
- 真实 Hy3 API：未验证。
- 真实桌面/IDE MCP 客户端：未验证。
- 干净工具安装：已在 `/tmp` 隔离目录通过 `uv tool install ./mcp_server` 安装，版本和帮助命令可用。
- 构建产物：wheel 与 sdist 均成功构建；从 wheel 隔离安装后两个控制台命令均可用。
- 最终收工复验：29 项测试、Ruff、compileall、wheel、sdist、敏感信息扫描和 `git diff --check` 均通过。

### 已建立收工流程

当用户明确表达“收工”“结束”等阶段结束意图时，将依次执行最终检查与测试、更新当前状态、追加项目日志、刷新 `HANDOFF.md`、检查敏感信息、提交并推送当前功能分支。普通开发阶段不会自动提交或推送。

## 当前关键实现

### 1. 配置延迟加载

导入 Server 和列出工具时不读取 API Key。只有工具真正执行时才创建默认服务并校验 Hy3 配置。这使客户端可以先完成 MCP 初始化，也使自动化测试不依赖真实凭据。

### 2. 服务依赖可注入

`create_server()` 可以接收自定义 `ReviewService`。测试使用 Fake Analyzer，生产运行使用真实 `Hy3Client`。这样既验证了 MCP 完整调用链，又不会把 Mock 行为混入生产代码。

### 3. 只读 Git 命令

Git 层只调用固定参数形式的 `git diff` 和 `git rev-parse`，没有 Shell 拼接，也不提供文件修改、提交或推送能力。`git diff` 同时禁用外部 diff 和仓库自定义 textconv。仓库路径必须位于 `HY3_WORKSPACE_ROOT` 内。

### 4. 敏感内容和长度控制

标准 Git diff 中涉及 `.env`、私钥和常见凭据文件的完整 section 会被省略。超过 `HY3_MAX_DIFF_CHARS` 的内容会被截断，并在传给 Hy3 的内容中明确标记原始长度和截断状态。

### 5. 场景化推理模式

- 代码审查：`high`
- 测试建议：`high`
- 代码解释：`low`
- PR 摘要：`no_think`

这些值已经通过单元测试确认会进入 OpenAI 兼容请求的 `chat_template_kwargs.reasoning_effort`，但仍需真实 Hy3 接口确认服务端是否接受相同参数结构。

## 当前风险与依赖

### 真实 Hy3 API 尚不可用

需要有效的 `HY3_API_KEY`、`HY3_BASE_URL` 和服务端实际模型名，才能确认认证方式、参数兼容性、响应质量和超时设置。腾讯云公开提供混元 OpenAI 兼容接口，但目前公开生文模型页没有明确列出 Hy3，不能用其他混元模型替代 Hy3 验收。优先向活动方确认 Hy3 专用 API 或其认可的服务商；本地自部署需要多卡大显存环境。

### 客户端配置尚未完成

Cursor 和 CodeBuddy 配置模板已经完成，但本机尚未安装 Cursor、CodeBuddy、WorkBuddy 或 Cline，因此没有完成真实连接和工具调用。建议在真实 Hy3 API 打通后安装 Cursor 与 CodeBuddy，Cline 保留为兼容性备用选择。

### 敏感文件过滤不是通用秘密扫描器

当前过滤针对带 `diff --git` 文件头的标准 diff 和常见敏感文件名，不能保证识别普通源文件中意外硬编码的所有秘密。后续需要在 README 明确边界，并考虑增加可配置排除规则或秘密模式脱敏。

### 大型 diff 当前只截断

当前不会按文件分片后汇总。真实 API 验证后，需要根据输出质量和 API 上下文限制决定是否实现分片审查。

## 下一步

当前最高优先级是从“Mock 可运行”推进到“真实环境可用”：

1. 向活动方取得或确认可用于本 Issue 的 Hy3 API：Base URL、API Key、模型名、计费/额度和 `reasoning_effort` 支持方式。
2. 使用真实 Hy3 API 对 4 个工具执行小型 diff 冒烟测试，确认模型名、认证和 `reasoning_effort` 参数。
3. 根据真实输出调整 Prompt、温度、错误处理和结果格式。
4. 安装 Cursor，使用已有项目级配置完成首次真实调用。
5. 安装 CodeBuddy，使用已有项目级配置或 CLI 命令完成第二客户端验证；必要时使用 Cline 补充兼容验证。
6. 录制固定 Demo diff 的视频或 GIF。

如果真实 API 凭据暂时不可用，可以先完成客户端配置模板、更多 Git 边界测试和 README，但不能把这些工作替代真实 Hy3 验证。

需要用户执行的外部操作已经独立整理在 [`mcp-user-actions.md`](./mcp-user-actions.md)。当前剩余关键项都依赖活动方 API、桌面客户端账号/安装或人工录屏。

## 当前完成度定义

已完成的是“核心代码与本地自动化闭环”。尚未完成的是活动要求中的真实 Hy3 推理验证、至少两个 MCP 客户端验证、最终安装文档、Demo 和上游 PR。
