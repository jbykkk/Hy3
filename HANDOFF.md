# Hy3 Code Review MCP Server 交接说明

> 最后更新：2026-07-14
>
> 当前阶段：精简交付已推送个人 `main`，等待创建上游 PR

## 1. 当前目标

本项目正在完成犀牛鸟活动 Issue“Build an MCP Server powered by Hy3”。当前选择的应用场景是代码评审：开发一个通过本地 stdio 运行的 Python MCP Server，读取 Git diff，并调用 Hy3 生成代码审查、变更解释、测试建议和 PR 摘要。

最终应从参与者个人 fork 向上游 `Tencent-Hunyuan/Hy3:rhinobird2026` 提交 Pull Request。

## 2. Git 与工作区状态

- 仓库：参与者个人 fork `https://github.com/jbykkk/Hy3`。
- 当前功能分支：`feat/hy3-code-review-mcp`。
- 功能分支从个人 fork 的 `main` 创建。
- 2026-07-14 已只读获取上游 `rhinobird2026`；目标提交 `8a12d9a` 正是当前功能分支 merge base，PR compare 不会夹带其他基线历史。
- 上一轮工程改动已提交并推送；2026-07-14 新增 `.env` 加载支持、客户端模板调整和验证文档，目前尚未提交。重新接手时以 `git status -sb` 和 `git log -1` 复核实际状态。
- `要求.md` 是用户提供的未跟踪活动要求文件，默认不要修改或纳入提交，除非用户明确要求。
- `.venv`、pytest/ruff 缓存和 `__pycache__` 不应提交。
- 根 `.gitignore` 已显式忽略 `.venv/`、`.pytest_cache/` 和 `.ruff_cache/`。
- 功能分支 MCP 收口提交：`0b0c4e6`，只提交 `mcp_server/` 的最新改动。
- 个人 `main` 精简交付提交：`d4ba589`，已推送并与 `origin/main` 同步。
- `main` 当前在 `/tmp/hy3-main-delivery-20260714` 独立 worktree 中；该 worktree 干净。
- `d4ba589` 只新增 23 个 `mcp_server/` 文件，没有修改 main 原有文件，也没有包含 AGENTS、HANDOFF、docs、要求或录屏。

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
- `docs/mcp-requirements-checklist.md` 已按根 `要求.md` 逐项映射活动要求与实现证据。
- `docs/mcp-pr-description.md` 是可直接用于上游 PR 的详细文案草稿。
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
- 四个工具具有明确的使用场景、相邻工具选择和预期输出描述，并声明只读、非破坏、幂等注解。
- 工具失败统一返回 MCP `isError=true`，文本和 `structuredContent` 均包含稳定错误码、消息、建议操作和可重试标记。

### 已实现工具

- `review_git_diff`
- `explain_code_changes`
- `suggest_test_cases`
- `generate_pr_summary`

所有工具都接受 Git diff 来源参数，并通过 `ReviewService` 调用统一的 Hy3 分析接口。

### Hy3 接入

- 使用 OpenAI Python SDK 的 `AsyncOpenAI` 调用 OpenAI 兼容 Chat Completions。
- 运行配置来自环境变量：
  - `HY3_ENV_FILE`
  - `HY3_API_KEY`
  - `HY3_BASE_URL`
  - `HY3_MODEL`
  - `HY3_REASONING_EFFORT`
  - `HY3_TIMEOUT`
  - `HY3_MAX_DIFF_CHARS`
  - `HY3_WORKSPACE_ROOT`
- 已处理连接失败、超时、HTTP 错误、无 choices 和空文本响应。
- 已测试模型名、消息和 `chat_template_kwargs.reasoning_effort` 的请求构造。
- 支持显式读取 dotenv 文件，进程环境变量覆盖文件值。
- TokenHub Base URL、认证和 `hy3` 模型真实推理均已验证；冒烟结果正确识别了 SQL 注入回归。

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
- Cursor 与 CodeBuddy CN 已安装并打开当前项目。本机已生成被 Git 忽略的 `.cursor/mcp.json` 与 `.mcp.json`。Cursor 已确认绿色连接、全部 4 个工具、真实 `review_git_diff` 调用和 `EMPTY_DIFF` 结构化错误；CodeBuddy 已获取同一 Server 工具并成功调用 `suggest_test_cases`。双客户端核心验收为 `2/2`。
- Cursor 与 CodeBuddy 正式录屏均已完成；按用户当前指令不处理或提交视频，创建 PR 时由用户上传。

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

- pytest：41 passed；
- Ruff：全部检查通过；
- compileall：通过；
- stdio 集成测试实际启动 Server 子进程，完成初始化、发现全部 4 个工具，并验证结构化错误结果。
- 使用隔离的 `/tmp` 工具目录执行 `uv tool install ./mcp_server` 成功，生成的命令可以输出版本和帮助。
- wheel 和 sdist 构建成功；从 wheel 隔离安装后，MCP Server 与真实 API 冒烟测试两个命令均可用。
- 2026-07-14 main 独立 worktree 重新安装后运行 41 项测试、Ruff、compileall 和 wheel/sdist 构建，结果均通过。

自动化结果验证本地代码、Mock Hy3 路径和 MCP stdio 协议；TokenHub 真实 API 冒烟调用已通过；Cursor 与 CodeBuddy 均已有真实 MCP 工具调用证据。CodeBuddy 在结束旧进程后复跑，SQL 注入测试已转为参数化查询和注入阻断等修复后安全行为。个人信息日志建议仍有模型质量波动，已补通用脱敏提示，但不影响 MCP 功能验收。

## 5. 关键文件入口

- `AGENTS.md`：必须遵守的项目协作规范。
- `docs/mcp-project-status.md`：当前状态、风险和下一步。
- `docs/mcp-implementation-plan.md`：完整实施路线和验收清单。
- `docs/mcp-project-log.md`：详细历史记录。
- `docs/mcp-user-actions.md`：必须由用户完成的 API、客户端和录屏操作。
- `docs/mcp-requirements-checklist.md`：活动原始要求与实现/证据的逐条核对。
- `docs/mcp-pr-description.md`：上游 PR 标题与正文草稿。
- `mcp_server/pyproject.toml`：包、依赖和控制台入口。
- `mcp_server/src/hy3_code_review_mcp/server.py`：FastMCP Server 和 4 个工具。
- `mcp_server/src/hy3_code_review_mcp/config.py`：环境配置。
- `mcp_server/src/hy3_code_review_mcp/hy3_client.py`：Hy3 API 客户端。
- `mcp_server/src/hy3_code_review_mcp/git_service.py`：Git diff 和安全限制。
- `mcp_server/src/hy3_code_review_mcp/prompts.py`：场景化 Prompt。
- `mcp_server/src/hy3_code_review_mcp/review_service.py`：应用服务编排。
- `mcp_server/src/hy3_code_review_mcp/tool_errors.py`：统一 MCP 结构化错误结果。
- `mcp_server/tests/`：当前自动化测试。

## 6. 尚未完成

- 用户从个人 fork `main` 向上游活动分支创建 PR，并在描述中附 Demo。
- 用户在 GitHub PR 描述中附上已经录制的 Cursor 与 CodeBuddy Demo。
- 用户向上游 `Tencent-Hunyuan/Hy3:rhinobird2026` 创建 PR；不得由自动化流程直接创建或合并。

## 7. 风险与外部依赖

### TokenHub Key 与真实额度

根 `.env` 已使用 TokenHub Base URL 和 `hy3` 模型，新 Key 的真实冒烟调用成功。不要把凭据写入仓库或聊天；自动化继续使用 Fake Analyzer，只在验收时调用真实 API。接口已确认接受当前使用的：

```json
{"chat_template_kwargs": {"reasoning_effort": "high"}}
```

### 敏感内容过滤边界

当前不是通用秘密扫描器。过滤主要依赖标准 `diff --git` 文件 section 和常见敏感文件名，不能保证识别普通源文件中所有硬编码秘密。客户端文档需要明确提醒用户审查发送给远端模型的 diff。

### 大型 diff

当前仅做字符上限截断，没有按文件分片和二次汇总。应在真实 API 测试后再决定是否增加复杂度。

### 客户端环境

Cursor 与 CodeBuddy CN 的验收均已完成。CodeBuddy 修正后结果已把 SQL 注入测试转为阻断注入、恢复参数化查询和记录预修复失败信号，足以作为 Demo。模型对邮箱日志敏感性的措辞不完全稳定，应作为输出质量边界说明，不继续阻塞交付。

## 8. 下一步执行顺序

1. 检查当前分支和未提交文件，确认交接状态没有变化。
2. 用户使用 `docs/mcp-pr-description.md` 从个人 fork `main` 创建 PR，上传两个 Demo，并确认 Base 为 `rhinobird2026`。

第 1 步仍需作为每次接手的常规安全检查执行；当前未提交改动尚未执行收工流程。

## 9. 收工规则

用户说“收工”“结束”等明确结束语时，应执行 `AGENTS.md` 中的完整流程：验证、更新状态、追加日志、刷新本文件、检查敏感信息、提交并推送当前功能分支，最后报告 commit、推送目标和未完成事项。
