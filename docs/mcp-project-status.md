# Hy3 Code Review MCP Server 项目状态

> 最后更新：2026-07-14
>
> 当前阶段：精简交付已推送个人 `main`，等待创建上游 PR

## 当前结论

项目已完成可交付闭环，并按用户要求选择性合入个人 `main`：`main` 新提交 `d4ba589` 只新增自包含的 `mcp_server/`，没有带入 `AGENTS.md`、项目记录、交接文档、活动要求、录屏或根 README 改动。标准 Python 包可以通过一条 `uv tool install` 命令安装，stdio MCP Server 可以启动，4 个代码评审工具能够被客户端发现，并通过真实 Hy3 完成端到端调用。

自动化验证继续使用 Mock Hy3 响应，避免测试消耗真实额度。TokenHub 真实冒烟、Cursor 的 `review_git_diff` 与结构化错误、CodeBuddy 的 `suggest_test_cases` 均已成功。CodeBuddy 在新进程中复跑后，SQL 注入相关测试已经改为参数化查询、注入阻断和“修复后安全结果/预修复失败信号”，可用于 Demo。邮箱日志建议仍有模型判断不够严格的地方，已增加通用个人信息脱敏提示，但不再把单次生成质量作为 MCP 功能验收阻塞项。

完整路线见 [`mcp-implementation-plan.md`](./mcp-implementation-plan.md)，活动验收矩阵见 [`mcp-requirements-checklist.md`](./mcp-requirements-checklist.md)，PR 文案见 [`mcp-pr-description.md`](./mcp-pr-description.md)。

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
- 四个工具已补充清晰的选择条件、相邻工具区别、预期输出，以及只读、非破坏、幂等注解。
- 工具失败统一返回 MCP `isError=true` 和机器可读错误结构，包含稳定错误码、消息、建议操作与可重试标记。
- Git 与 Hy3 异常已区分输入错误、路径越界、无效仓库/引用、空 diff、Git 超时、认证、限流、连接、请求超时和服务端错误。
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
- 已在隔离目录验证 `uv tool install ./mcp_server`，并验证 wheel、sdist 构建及 wheel 重新安装。
- 已依据根 `要求.md` 建立逐条验收矩阵，确认所有仓库内工程交付项满足要求。
- 已完成 Cursor 与 CodeBuddy 客户端录屏，并准备可直接粘贴到上游 PR 的详细描述。
- 已读取上游 `rhinobird2026`，确认目标提交 `8a12d9a` 是当前功能分支 merge base，PR 不会夹带其他基线历史。

### 验证结果

- pytest：`41 passed`。
- Ruff：全部检查通过。
- Python `compileall`：通过。
- stdio 集成测试：实际启动 Server 子进程，完成 MCP 初始化、发现全部 4 个工具，并验证结构化错误结果保留 `isError=true`。
- Mock 端到端测试：工具调用可以经过 diff 处理、Prompt 构建和分析接口返回 MCP `TextContent`。
- 真实 Hy3 API：TokenHub `hy3` 模型冒烟调用通过，接受当前 `reasoning_effort=high` 请求结构并返回有效中文审查结果。
- 真实桌面/IDE MCP 客户端：Cursor 与 CodeBuddy 均已发现并成功调用 MCP 工具，双客户端验收 `2/2`。
- 干净工具安装：已在 `/tmp` 隔离目录通过 `uv tool install ./mcp_server` 安装，版本和帮助命令可用。
- 构建产物：wheel 与 sdist 均成功构建；从 wheel 隔离安装后两个控制台命令均可用。
- 新增显式 `HY3_ENV_FILE` 支持，dotenv 中的配置可直接用于 Server、冒烟命令和客户端；进程环境变量具有更高优先级。
- 根 `.env` 已规范化为标准变量名、权限收紧为 `600`，并加入 Git ignore；真实值从未进入输出或补丁。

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

真实 TokenHub 冒烟调用已经确认 `high` 参数结构可被当前 `hy3` 模型接受。

### 6. 客户端可自修正的工具错误

成功路径继续返回便于阅读的 Markdown。配置、Git 和 Hy3 失败则返回 `CallToolResult`，设置 `isError=true`，并在文本与 `structuredContent` 中同时提供 `code`、`message`、`suggested_action` 和 `retryable`。这让不支持结构化内容的客户端仍能读取 JSON，也让支持结构化内容的客户端可以稳定采取修复或重试动作。

## 当前风险与依赖

### TokenHub 配置已可用，但仍需控制真实调用成本

Base URL 已确认为 `https://tokenhub.tencentmaas.com/v1`，当前模型为 `hy3`。新 Key 的配置检查和真实冒烟调用已经通过，之前的 401002 阻塞已解除。真实 Key 只保存在权限为 `600` 且被 Git 忽略的根 `.env` 中；后续测试应优先使用 Mock，仅在客户端验收和输出质量检查时消耗真实额度。

### Cursor 与 CodeBuddy 核心验收通过

Cursor 与 CodeBuddy CN 已安装并使用被 Git 忽略的本机项目配置。Cursor 已完成绿色连接、4 工具发现、固定 Demo diff 的真实 `review_git_diff` 调用和 `EMPTY_DIFF` 错误展示。CodeBuddy 已获取同一 Server 的工具并成功调用 `suggest_test_cases`，输出覆盖正常、边界、失败、安全和回归场景，识别 SQL 注入与邮箱日志泄露。双客户端核心验收已经满足。

CodeBuddy 首次真实输出暴露了测试生成语义问题：个别建议把“注入发生”或“不再参数化”当作通过条件。测试 Prompt 已修正为缺陷测试必须断言修复后的安全结果，并要求明确预修复失败信号。结束旧 MCP 子进程后复跑，新结果已经生成 `test_find_user_sql_injection_blocked`、`test_find_user_uses_parameterized_query` 等面向修复后行为的测试。针对日志中个人信息的判断仍存在模型能力波动，源码已增加原始个人信息不得出现在日志中的通用约束，自动化检查通过，不要求继续消耗额度反复调参。

### 敏感文件过滤不是通用秘密扫描器

当前过滤针对带 `diff --git` 文件头的标准 diff 和常见敏感文件名，不能保证识别普通源文件中意外硬编码的所有秘密。后续需要在 README 明确边界，并考虑增加可配置排除规则或秘密模式脱敏。

### 大型 diff 当前只截断

当前不会按文件分片后汇总。真实 API 验证后，需要根据输出质量和 API 上下文限制决定是否实现分片审查。

## 下一步

当前最高优先级是完成 PR 外部交付：

1. 由用户以 [`mcp-pr-description.md`](./mcp-pr-description.md) 为基础，从个人 fork `main` 创建 PR，并附 Cursor 与 CodeBuddy Demo。
2. PR 的 Base 必须选择 `Tencent-Hunyuan/Hy3:rhinobird2026`。

需要用户执行的外部操作已经独立整理在 [`mcp-user-actions.md`](./mcp-user-actions.md)。当前剩余关键外部事项只有 PR 页面上传 Demo 和创建 PR。

## 当前完成度定义

已完成的是“核心代码、标准包、本地自动化、真实 Hy3 API、两个 MCP 客户端验证、Demo 录制、PR 文案，以及精简 main 集成与推送”。尚未完成的是用户在 GitHub 上附 Demo 并创建上游 PR。
