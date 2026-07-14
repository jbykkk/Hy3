# Hy3 代码评审 MCP Server 活动要求核对

> 核对基线：根目录 `要求.md`
>
> 核对日期：2026-07-14

## 结论

代码、包、README 和客户端验证已经覆盖活动要求中的全部工程交付项。当前仓库直接提供
可安装的 `mcp_server/` Python 包，用户可以在仓库根目录执行一条命令安装：

```bash
uv tool install ./mcp_server
```

本项目已在隔离目录验证源码安装，并成功构建标准 wheel 与 sdist；从 wheel 重新安装后，
`hy3-code-review-mcp` 和 `hy3-code-review-smoke-test` 两个控制台命令均可运行。因此无需将
生成的二进制包提交到 Git，也不依赖项目预先发布到 PyPI。

尚需在 GitHub PR 页面完成的外部交付动作只有：附上已录制的客户端 Demo，以及确认 PR
目标仓库和 Base branch。它们不能由仓库内的代码或自动化测试代替。

## 逐项核对

| 活动要求 | 实现与证据 | 状态 |
|---|---|---|
| 使用 MCP Python SDK 或 TypeScript SDK，遵循 MCP 协议 | `mcp_server/src/hy3_code_review_mcp/server.py` 使用 MCP Python SDK `FastMCP`，以 MCP stdio 运行；集成测试实际完成初始化、工具发现和工具错误调用 | 已满足 |
| 至少暴露 3 个 tool，名称、参数和功能说明清晰 | 提供 `review_git_diff`、`explain_code_changes`、`suggest_test_cases`、`generate_pr_summary` 共 4 个工具；每个工具均有 docstring、Pydantic 参数描述、标题及只读注解 | 已满足 |
| Server 内部调用 Hy3 API 完成核心推理 | `hy3_client.py` 使用 `AsyncOpenAI` 调用 OpenAI 兼容 Chat Completions，Base URL、Key 和模型均可配置；TokenHub `hy3` 真实冒烟调用已通过 | 已满足 |
| 可额外接入数据源或外部工具 | `git_service.py` 以只读方式接入本地 Git，支持 working tree、staged、refs 和调用方提供的 unified diff | 已满足 |
| 本地 stdio 运行，不要求公网部署 | 控制台入口 `hy3-code-review-mcp` 明确调用 `mcp.run(transport="stdio")` | 已满足 |
| 不得硬编码 API Key，须通过环境变量传入 | `Settings.from_env()` 从 `HY3_*` 环境变量或显式 `HY3_ENV_FILE` 读取配置；示例只含占位符，本机 `.env` 被 Git 忽略 | 已满足 |
| 至少 2 个不同 MCP 客户端验证 | Cursor 已完成连接、4 工具发现、真实审查及 `EMPTY_DIFF` 错误调用；CodeBuddy 已发现 Server 并真实调用 `suggest_test_cases` | 已满足 |
| CodeBuddy / WorkBuddy 提供项目级配置或 CLI 命令 | `examples/codebuddy.mcp.json` 提供项目级配置；README 提供 `codebuddy mcp add-json --scope project`、状态检查和可运行 Prompt | 已满足 |
| 打包为可一键安装形式，不要求发布 PyPI | `pyproject.toml` 使用 Hatchling，声明依赖和两个 console scripts；`uv tool install ./mcp_server`、wheel、sdist、wheel 隔离安装均已验证 | 已满足 |
| 完整 README，含安装、配置和使用示例 | `mcp_server/README.md` 覆盖安装、环境变量、Cursor/CodeBuddy 配置、调用 Prompt、开发验证、故障排查和安全边界 | 已满足 |
| 录制 MCP 客户端实际调用 Demo | Cursor 和 CodeBuddy 录屏已经完成；视频应由提交者在 PR 页面上传或提供公开链接，仓库不提交原始大文件 | 已录制，待附到 PR |
| 基于活动分支开发并向 `rhinobird2026` 提交 PR | 已读取上游目标提交 `8a12d9a` 并确认它正是功能分支 merge base，compare 不夹带其他基线历史；创建 PR 时必须选择 `Tencent-Hunyuan/Hy3:rhinobird2026` 为 Base | 分支基线已验证，待提交者创建 PR |

## MCP Server 交付内容

### 可安装包

- 包名：`hy3-code-review-mcp`
- 版本：`0.1.0`
- Python：`>=3.11`
- 主命令：`hy3-code-review-mcp`
- 真实 API 自检命令：`hy3-code-review-smoke-test`
- 运行依赖：MCP Python SDK、OpenAI Python SDK、python-dotenv
- 交付目录：`mcp_server/`

构建验证生成：

- `hy3_code_review_mcp-0.1.0-py3-none-any.whl`
- `hy3_code_review_mcp-0.1.0.tar.gz`

这些是可重复生成的构建产物，不应提交到 Git；评审者可以直接运行安装命令验证。

### 工具能力

1. `review_git_diff`：按正确性、安全性、性能和可维护性审查 diff。
2. `explain_code_changes`：解释变更目的、行为影响、兼容性和潜在回归。
3. `suggest_test_cases`：生成正常、边界、失败、回归和安全测试建议。
4. `generate_pr_summary`：生成有 diff 证据支撑的 PR 标题、摘要、风险和验证清单。

四个工具共享统一的 diff 来源和 Hy3 客户端，但使用独立任务 Prompt 与推理强度。全部工具
为只读操作，不会修改、提交或推送调用方代码。

### 安全与兼容性

- 工作区路径限制在 `HY3_WORKSPACE_ROOT` 内；
- Git 命令使用固定参数数组，不执行调用方提供的 Shell；
- 禁用 Git external diff 和 textconv；
- 常见凭据文件的完整 diff section 会被省略；
- 大型 diff 有字符上限和明确截断标记；
- diff 在 Prompt 中被标记为不可信数据，减少提示注入影响；
- stdout 只承载 MCP stdio 协议；
- 配置、Git 和 Hy3 异常返回 `isError=true` 的稳定结构化错误。

## PR 前最终人工检查

- 在 PR 描述中上传或链接 Cursor 与 CodeBuddy Demo；
- 确认 Demo 画面不包含 API Key 或 `.env` 内容；
- Base repository 选择 `Tencent-Hunyuan/Hy3`；
- Base branch 选择 `rhinobird2026`；
- Compare branch 选择个人 fork 的 `main`，其中已推送的 `d4ba589` 是只包含 `mcp_server/` 的精简交付提交；
- 不把本机 `.env`、`.cursor/mcp.json`、`.mcp.json`、虚拟环境或原始视频加入提交。
