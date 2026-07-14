# PR 标题

```text
feat: add Hy3-powered code review MCP server
```

# PR 描述

## 背景

本 PR 面向犀牛鸟实战 Issue “Build an MCP Server powered by Hy3”，选择“代码评审”作为
应用场景，新增一个可由 Cursor、CodeBuddy 等 MCP 客户端直接启动的本地 stdio Server。

Server 读取 Git diff 或调用方提供的 unified diff，通过 OpenAI 兼容接口调用 Hy3，并将
模型能力封装为代码审查、变更解释、测试建议和 PR 摘要工具。第一版保持严格只读，不会
修改、提交或推送用户代码。

## 实现内容

### MCP 工具

| Tool | 用途 | 推理模式 |
|---|---|---|
| `review_git_diff` | 识别正确性、安全性、性能和可维护性问题，输出证据、严重度、影响与修复建议 | `high` |
| `explain_code_changes` | 解释变更目的、行为、兼容性和潜在回归 | `low` |
| `suggest_test_cases` | 生成正常、边界、失败、回归与安全测试建议 | `high` |
| `generate_pr_summary` | 生成 PR 标题、摘要、风险和验证清单 | `no_think` |

所有工具均提供完整参数 schema、选择说明和返回格式说明，并声明为只读、非破坏、幂等。
支持以下 diff 来源：

- 工作区未暂存改动；
- 暂存区改动；
- 一个 Git 引用到工作区，或两个引用之间的差异；
- 调用方直接提供的 unified diff。

### Hy3 接入

- 使用 OpenAI Python SDK 的 `AsyncOpenAI` 调用 Hy3 Chat Completions；
- `HY3_API_KEY`、`HY3_BASE_URL`、`HY3_MODEL` 等全部通过环境变量配置；
- 支持使用 `HY3_ENV_FILE` 显式加载本地 dotenv，进程环境变量优先；
- 针对审查、解释、测试和 PR 摘要使用独立 Prompt 与推理强度；
- 处理认证、限流、连接、超时、服务端状态和空响应；
- 提供 `hy3-code-review-smoke-test`，无需 MCP 客户端即可验证真实 Hy3 接口。

### 只读 Git 与安全边界

- 仓库路径必须位于 `HY3_WORKSPACE_ROOT`；
- 只运行固定参数的 `git diff` 和 `git rev-parse`，不执行调用方拼接的 Shell；
- 禁用 external diff 与 textconv；
- 拒绝危险 Git ref，并限制单次 diff 大小；
- 省略 `.env`、私钥和常见凭据文件的完整 diff section；
- 将 diff 作为不可信数据放入明确 Prompt 边界，降低代码内提示注入影响；
- stdout 仅用于 MCP stdio 协议；
- 失败以 MCP `isError=true` 返回，同时提供稳定错误码、建议操作和 `retryable` 标志。

### 安装与客户端接入

仓库直接提供标准 Python 包，不要求发布到 PyPI：

```bash
uv tool install ./mcp_server
```

同时提供：

- Cursor 项目级 `.cursor/mcp.json` 模板；
- CodeBuddy 项目级 `.mcp.json` 模板；
- CodeBuddy `mcp add-json --scope project` 命令；
- 固定安全缺陷 Demo diff；
- 安装、配置、调用 Prompt、故障排查和安全说明。

## 验证结果

- `pytest`：40 passed；
- Ruff：通过；
- Python `compileall`：通过；
- MCP stdio 集成测试：实际启动子进程，完成初始化、4 工具发现和结构化错误调用；
- 包验证：`uv tool install ./mcp_server` 在隔离目录安装成功；
- 构建验证：wheel 与 sdist 构建成功，从 wheel 隔离安装后两个控制台命令可用；
- 真实 Hy3：TokenHub `hy3` 冒烟调用成功，并返回有效中文代码审查；
- Cursor：连接成功、4 工具可见，真实 `review_git_diff` 和 `EMPTY_DIFF` 错误调用通过；
- CodeBuddy：Server 与工具发现成功，真实 `suggest_test_cases` 调用通过。

自动化测试中的 Hy3 响应使用 Fake Analyzer，不消耗真实 API 额度；TokenHub 冒烟和两个
客户端记录为真实外部调用，两类结果没有混淆。

## Demo

提交 PR 时请在这里拖入或链接已录制的视频：

- Cursor：展示 MCP Server 连接、4 工具发现、固定 diff 安全审查和结构化错误；
- CodeBuddy：展示项目级 MCP Server 发现以及 `suggest_test_cases` 真实调用。

<!-- 在 GitHub PR 编辑器中上传 Cursor Demo -->

<!-- 在 GitHub PR 编辑器中上传 CodeBuddy Demo -->

## 已知边界

- 当前敏感文件过滤不是通用秘密扫描器，调用远端 API 前仍应人工确认 diff；
- 超大 diff 当前采用截断并标记，尚未实现按文件分片汇总；
- Hy3 的自然语言输出存在单次生成波动，工具功能验收与具体措辞质量分开评估。

## 活动要求对应

- [x] MCP Python SDK + stdio；
- [x] 4 个描述完整的 MCP tools；
- [x] Hy3 API 完成核心推理；
- [x] API Key 仅通过环境变量或本地 dotenv 传入；
- [x] Cursor 与 CodeBuddy 两个不同客户端真实验证；
- [x] CodeBuddy 项目级配置、CLI 命令和可运行 Demo；
- [x] 可一键安装的 Python 包和完整 README；
- [x] 客户端 Demo 已录制（在 PR 中附视频）；
- [x] PR Base branch：`Tencent-Hunyuan/Hy3:rhinobird2026`。

分支基线已在提交前核对：上游 `rhinobird2026` 提交是当前功能分支的 merge base，PR 不会
夹带其他分支的历史改动。
