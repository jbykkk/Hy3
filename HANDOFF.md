# Hy3 Code Review MCP Server 交接说明

> 最后更新：2026-07-13
>
> 当前阶段：核心实现、客户端模板与安装验证完成，等待真实 Hy3 API 和两个 MCP 客户端实测

## 1. 当前目标

本项目正在完成犀牛鸟活动 Issue“Build an MCP Server powered by Hy3”。当前选择的应用场景是代码评审：开发一个通过本地 stdio 运行的 Python MCP Server，读取 Git diff，并调用 Hy3 生成代码审查、变更解释、测试建议和 PR 摘要。

最终应从参与者个人 fork 向上游 `Tencent-Hunyuan/Hy3:rhinobird2026` 提交 Pull Request。

## 2. Git 与工作区状态

- 仓库：参与者个人 fork `https://github.com/jbykkk/Hy3`。
- 当前功能分支：`feat/hy3-code-review-mcp`。
- 功能分支从个人 fork 的 `main` 创建。
- 本轮工程改动已通过收工验证，并按收工流程提交到当前功能分支、推送到个人 fork；重新接手时仍应以 `git status -sb` 和 `git log -1` 复核实际状态。
- `要求.md` 是用户提供的未跟踪活动要求文件，默认不要修改或纳入提交，除非用户明确要求。
- `.venv`、pytest/ruff 缓存和 `__pycache__` 不应提交。
- 根 `.gitignore` 已显式忽略 `.venv/`、`.pytest_cache/` 和 `.ruff_cache/`。

开始新一轮工作时先运行：

```bash
git branch --show-current
git status --short
```

不要回滚或删除无法确认归属的用户改动。

## 3. 已完成内容

### 项目与协作基础

- 根目录 `AGENTS.md` 已记录开发、文档、沟通、收工和交接规范。
- 已建立三份项目管理文档：
  - `docs/mcp-implementation-plan.md`
  - `docs/mcp-project-status.md`
  - `docs/mcp-project-log.md`
- 已创建独立 Python 包 `mcp_server/`。

### MCP Server

- 使用 MCP Python SDK 的 FastMCP 实现。
- 传输方式为本地 stdio。
- 控制台入口为 `hy3-code-review-mcp`。
- MCP SDK 依赖锁定在稳定 1.x：`mcp>=1.27,<2`；本地已验证版本为 1.28.1。
- Server 导入和工具发现不要求 API Key；工具实际调用时才延迟加载环境配置。
- `create_server()` 支持注入 `ReviewService`，便于使用 Mock Analyzer 完成端到端测试。
- 命令支持 `--help`、`--version` 和不泄露 Key 的 `--check-config`。
- 独立命令 `hy3-code-review-smoke-test` 可以在不安装 MCP 客户端的情况下发起一次真实 Hy3 审查。
- 默认生产服务在进程内复用同一个 Hy3 HTTP 客户端，避免每次工具调用重复创建连接池。

### 已实现工具

- `review_git_diff`
- `explain_code_changes`
- `suggest_test_cases`
- `generate_pr_summary`

所有工具都接受 Git diff 来源参数，并通过 `ReviewService` 调用统一的 Hy3 分析接口。

### Hy3 接入

- 使用 OpenAI Python SDK 的 `AsyncOpenAI` 调用 OpenAI 兼容 Chat Completions。
- 运行配置来自环境变量：
  - `HY3_API_KEY`
  - `HY3_BASE_URL`
  - `HY3_MODEL`
  - `HY3_REASONING_EFFORT`
  - `HY3_TIMEOUT`
  - `HY3_MAX_DIFF_CHARS`
  - `HY3_WORKSPACE_ROOT`
- 已处理连接失败、超时、HTTP 错误、无 choices 和空文本响应。
- 已测试模型名、消息和 `chat_template_kwargs.reasoning_effort` 的请求构造。
- 尚未使用真实 Hy3 API 验证。

### Git 与安全边界

- 支持 working tree、staged、refs 和直接提供 diff。
- 仓库路径必须位于 `HY3_WORKSPACE_ROOT` 内。
- Git 使用固定参数数组运行，不执行调用方拼接的 Shell。
- `git diff` 禁用外部 diff 和仓库自定义 textconv。
- 拒绝危险 Git 引用。
- 空 diff 返回错误，超长 diff 被截断并标注。
- 标准 Git diff 中常见 `.env`、私钥和凭据文件 section 会被省略。
- 第一版完全只读，不修改文件、不提交、不推送用户代码。

### Prompt

- 4 类任务使用独立场景 Prompt。
- diff 被包含在 `<untrusted_diff>` 边界中。
- 系统提示要求忽略代码注释或字符串里的提示式指令，并禁止虚构文件、行号、测试结果和仓库上下文。
- 当前推理模式：审查和测试为 `high`，解释为 `low`，PR 摘要为 `no_think`。

### 客户端模板与 Demo

- `mcp_server/examples/cursor.mcp.json`：Cursor 项目级配置模板。
- `mcp_server/examples/codebuddy.mcp.json`：CodeBuddy 项目级配置模板。
- README 提供 CodeBuddy `mcp add-json --scope project` 命令。
- `mcp_server/examples/demo-security-bug.diff`：包含 SQL 注入回归和个人信息日志风险的固定演示输入。
- 当前电脑未安装 Cursor、CodeBuddy、WorkBuddy 或 Cline，模板尚未真实客户端验证。

## 4. 本地环境与命令

用户偏好直接使用 `uv pip install`，而不是 `uv sync`。当前环境使用：

```bash
cd mcp_server
uv venv
uv pip install --python .venv/bin/python -e . pytest pytest-asyncio ruff
```

本地虚拟环境已经创建在 `mcp_server/.venv`。关键实测版本：

- Python 3.12.10
- mcp 1.28.1
- openai 2.45.0
- pytest 9.1.1
- ruff 0.15.21

运行 Server：

```bash
cd mcp_server
.venv/bin/hy3-code-review-mcp
```

运行验证：

```bash
cd mcp_server
.venv/bin/pytest -q
.venv/bin/ruff check .
.venv/bin/python -m compileall -q src tests
```

最近结果：

- pytest：29 passed；
- Ruff：全部检查通过；
- compileall：通过；
- stdio 集成测试实际启动 Server 子进程，完成初始化并发现全部 4 个工具。
- 使用隔离的 `/tmp` 工具目录执行 `uv tool install ./mcp_server` 成功，生成的命令可以输出版本和帮助。
- wheel 和 sdist 构建成功；从 wheel 隔离安装后，MCP Server 与真实 API 冒烟测试两个命令均可用。
- 本次收工再次运行 29 项测试、Ruff、compileall、wheel/sdist 构建、敏感信息扫描和 `git diff --check`，结果均通过。

这些结果验证的是本地代码、Mock Hy3 路径和 MCP stdio 协议，不代表真实 Hy3 API 或 Cursor/CodeBuddy 已验证。

## 5. 关键文件入口

- `AGENTS.md`：必须遵守的项目协作规范。
- `docs/mcp-project-status.md`：当前状态、风险和下一步。
- `docs/mcp-implementation-plan.md`：完整实施路线和验收清单。
- `docs/mcp-project-log.md`：详细历史记录。
- `docs/mcp-user-actions.md`：必须由用户完成的 API、客户端和录屏操作。
- `mcp_server/pyproject.toml`：包、依赖和控制台入口。
- `mcp_server/src/hy3_code_review_mcp/server.py`：FastMCP Server 和 4 个工具。
- `mcp_server/src/hy3_code_review_mcp/config.py`：环境配置。
- `mcp_server/src/hy3_code_review_mcp/hy3_client.py`：Hy3 API 客户端。
- `mcp_server/src/hy3_code_review_mcp/git_service.py`：Git diff 和安全限制。
- `mcp_server/src/hy3_code_review_mcp/prompts.py`：场景化 Prompt。
- `mcp_server/src/hy3_code_review_mcp/review_service.py`：应用服务编排。
- `mcp_server/tests/`：当前自动化测试。

## 6. 尚未完成

- 使用真实 Hy3 API 调用 4 个工具。
- 根据真实输出质量调整 Prompt、温度、超时和返回格式。
- 安装 Cursor 并使用已有项目级 MCP 配置完成真实验证。
- 安装 CodeBuddy 并使用已有项目级配置或 CLI 添加命令完成验证。
- 必要时使用 Cline 作为第二客户端兼容性补充。
- 完善面向最终用户的一键安装说明和故障排查。
- 准备稳定的示例缺陷 diff。
- 录制 Demo 视频或 GIF。
- 在根 README 增加 MCP Server 入口。
- 执行干净环境安装检查。
- 提交、推送并向上游活动分支发起 PR。

## 7. 风险与外部依赖

### 真实 API 参数

需要用户向活动方取得或确认有效的 Hy3 Base URL、API Key 和模型名。不要把凭据写入仓库。腾讯云公开有混元 OpenAI 兼容 API，但当前公开生文模型列表没有明确列出 Hy3，不能擅自使用其他混元模型替代活动要求。需要确认活动 API 是否接受当前使用的：

```json
{"chat_template_kwargs": {"reasoning_effort": "high"}}
```

### 敏感内容过滤边界

当前不是通用秘密扫描器。过滤主要依赖标准 `diff --git` 文件 section 和常见敏感文件名，不能保证识别普通源文件中所有硬编码秘密。客户端文档需要明确提醒用户审查发送给远端模型的 diff。

### 大型 diff

当前仅做字符上限截断，没有按文件分片和二次汇总。应在真实 API 测试后再决定是否增加复杂度。

### 客户端环境

当前机器未安装 Cursor、CodeBuddy、WorkBuddy 或 Cline。建议在真实 Hy3 API 打通后安装 Cursor 与 CodeBuddy。如果 CodeBuddy 受账号或环境限制，应保留其项目级配置示例，并使用 Cline 补齐第二个真实客户端验证，但活动要求仍需逐条核对。

## 8. 下一步执行顺序

1. 检查当前分支和未提交文件，确认交接状态没有变化。
2. 按 `docs/mcp-user-actions.md` 向活动方获取或确认真实 Hy3 API 配置和允许的调用方式，只通过环境变量注入。
3. 先运行 `hy3-code-review-mcp --check-config`，再运行 `hy3-code-review-smoke-test --diff-file examples/demo-security-bug.diff`。
4. 验证另外 3 个工具，并记录真实 API 参数、延迟和输出问题。
5. 根据结果调整 Prompt 和异常处理，补对应回归测试。
6. 安装 Cursor，使用已有项目级配置执行真实调用。
7. 安装 CodeBuddy，使用已有配置或 CLI 命令完成第二客户端验证。
8. 完善 README、一键安装、根 README 入口和 Demo。
9. 按 `AGENTS.md` 收工流程更新状态、日志和本交接文档，再提交并推送。

本轮已完成第 9 步的工程收工。下一轮直接从第 2 步的活动方 Hy3 API 获取开始；第 1 步仍需作为每次接手的常规安全检查执行。

## 9. 收工规则

用户说“收工”“结束”等明确结束语时，应执行 `AGENTS.md` 中的完整流程：验证、更新状态、追加日志、刷新本文件、检查敏感信息、提交并推送当前功能分支，最后报告 commit、推送目标和未完成事项。
