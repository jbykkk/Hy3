# Hy3 Code Review MCP Server

一个通过本地 stdio 运行、由 Hy3 驱动的只读代码评审 MCP Server。它可以读取 Git diff，也可以接收调用方直接提供的 unified diff，然后调用 OpenAI 兼容的 Hy3 API 完成审查和总结。

> 当前状态：核心实现、Mock 端到端测试和 stdio 协议测试已完成；真实 Hy3 API、Cursor 和 CodeBuddy 验证尚未完成。客户端配置当前是待实测模板。

## 工具

| 工具 | 用途 | 默认推理模式 |
|---|---|---|
| `review_git_diff` | 输出带证据、严重度、影响和修复建议的代码审查 | `high` |
| `explain_code_changes` | 解释变更目的、行为、兼容性和潜在回归 | `low` |
| `suggest_test_cases` | 生成正常、边界、异常、回归和安全测试建议 | `high` |
| `generate_pr_summary` | 生成 PR 标题、摘要、风险和验证清单 | `no_think` |

所有工具支持以下 diff 来源：

- `working_tree`：当前未暂存改动；
- `staged`：暂存区改动；
- `refs`：一个 Git 引用到工作区，或两个引用之间的差异；
- `provided`：调用方直接传入的 unified diff。

## 环境要求

- Python 3.11 或更高版本；
- `uv`；
- 一个可用的 OpenAI 兼容 Hy3 API，包括 Base URL、API Key 和模型名。

## 安装

### 方式一：安装为 uv tool

在仓库根目录运行：

```bash
uv tool install ./mcp_server
```

确认命令可见：

```bash
hy3-code-review-mcp --help
```

检查环境变量配置但不启动 MCP 通信：

```bash
hy3-code-review-mcp --check-config
```

拿到真实 Hy3 API 后，可以在安装客户端前先执行一次独立冒烟测试：

```bash
hy3-code-review-smoke-test
```

该命令会使用内置的小型安全缺陷 diff 发起一次真实 Hy3 请求，可能消耗 API 额度。也可以传入工作区内的文件：

```bash
hy3-code-review-smoke-test --diff-file mcp_server/examples/demo-security-bug.diff
```

直接执行不带参数的命令会进入 stdio MCP 通信循环，因此通常应由 MCP 客户端启动。

### 方式二：项目虚拟环境

```bash
cd mcp_server
uv venv
uv pip install --python .venv/bin/python -e .
```

对应启动命令是：

```bash
/absolute/path/to/Hy3/mcp_server/.venv/bin/hy3-code-review-mcp
```

## 配置

Server 不自动读取 `.env`，所有配置都从启动进程的环境变量读取：

| 环境变量 | 必需 | 默认值 | 说明 |
|---|---:|---|---|
| `HY3_API_KEY` | 是 | 无 | Hy3 API Key；本地服务也应显式设置，例如 `EMPTY` |
| `HY3_BASE_URL` | 是 | 无 | OpenAI 兼容 API Base URL，例如 `http://127.0.0.1:8000/v1` |
| `HY3_MODEL` | 否 | `hy3` | API 使用的模型名 |
| `HY3_REASONING_EFFORT` | 否 | `high` | `high`、`low` 或 `no_think` |
| `HY3_TIMEOUT` | 否 | `120` | API 请求超时秒数 |
| `HY3_MAX_DIFF_CHARS` | 否 | `120000` | 单次发送给模型的最大 diff 字符数 |
| `HY3_WORKSPACE_ROOT` | 否 | Server 启动目录 | 允许访问的仓库根目录 |

开发时可以参考 `.env.example`，但不要提交真实 Key。

## Cursor 项目配置

Cursor 的项目级配置文件为 `.cursor/mcp.json`。复制模板：

```bash
mkdir -p .cursor
cp mcp_server/examples/cursor.mcp.json .cursor/mcp.json
```

启动 Cursor 前设置环境变量：

```bash
export HY3_MCP_COMMAND="$(pwd)/mcp_server/.venv/bin/hy3-code-review-mcp"
export HY3_API_KEY="your-key"
export HY3_BASE_URL="https://your-hy3-endpoint/v1"
export HY3_MODEL="hy3"
export HY3_REASONING_EFFORT="high"
```

模板使用 Cursor 的环境变量引用语法，并把 `HY3_WORKSPACE_ROOT` 设为 `${workspaceFolder}`。如果通过桌面图标启动 Cursor，需确认 GUI 进程可以读取这些环境变量；否则可在个人的、不提交版本控制的配置中填入本地值。

配置后在 Cursor 的 MCP 设置中确认 `hy3-code-review` 已连接并能看到 4 个工具。

## CodeBuddy 项目配置

CodeBuddy 推荐使用项目根目录 `.mcp.json`。复制模板：

```bash
cp mcp_server/examples/codebuddy.mcp.json .mcp.json
```

在启动 CodeBuddy 的环境中设置：

```bash
export HY3_MCP_COMMAND="$(pwd)/mcp_server/.venv/bin/hy3-code-review-mcp"
export HY3_API_KEY="your-key"
export HY3_BASE_URL="https://your-hy3-endpoint/v1"
export HY3_MODEL="hy3"
export HY3_REASONING_EFFORT="high"
export HY3_WORKSPACE_ROOT="$(pwd)"
```

也可以通过 CodeBuddy CLI 添加项目级 Server：

```bash
codebuddy mcp add-json --scope project hy3-code-review '{"type":"stdio","command":"${HY3_MCP_COMMAND}","env":{"HY3_API_KEY":"${HY3_API_KEY}","HY3_BASE_URL":"${HY3_BASE_URL}","HY3_MODEL":"${HY3_MODEL:-hy3}","HY3_REASONING_EFFORT":"${HY3_REASONING_EFFORT:-high}","HY3_WORKSPACE_ROOT":"${HY3_WORKSPACE_ROOT}"},"description":"Read-only Git diff review powered by Hy3"}'
```

查看连接状态：

```bash
codebuddy mcp list
codebuddy mcp get hy3-code-review
```

项目级 MCP Server 第一次连接时可能需要用户批准。不要使用跳过全部权限检查的方式来绕过正常审批。

## 可运行调用示例

### 审查工作区改动

在 Cursor 或 CodeBuddy Agent 中输入：

```text
请调用 hy3-code-review 的 review_git_diff 工具，审查当前仓库未暂存的改动。
repository_path 使用 "."，source 使用 "working_tree"，focus 使用 "all"，用中文返回。
```

### 使用固定 Demo diff

`examples/demo-security-bug.diff` 包含可重复展示的安全回归。将文件内容作为 `provided_diff` 传入：

```text
请读取 mcp_server/examples/demo-security-bug.diff 的内容，然后调用 review_git_diff：
source="provided"，provided_diff 使用该文件的完整内容，focus="security"，language="Chinese"。
请列出证据、影响和修复建议。
```

继续测试建议工具：

```text
针对同一份 diff 调用 suggest_test_cases，test_framework="pytest"，language="Chinese"。
```

预期 Hy3 能识别参数化 SQL 被替换为字符串拼接带来的 SQL 注入风险，并讨论新增日志对个人信息暴露的影响。真实输出以实际模型结果为准，README 不预先伪造调用结果。

## 本地开发与验证

```bash
cd mcp_server
uv venv
uv pip install --python .venv/bin/python -e . pytest pytest-asyncio ruff
.venv/bin/pytest -q
.venv/bin/ruff check .
.venv/bin/python -m compileall -q src tests
```

自动化测试包含一个真实 stdio 子进程测试：它启动 Server、完成 MCP 初始化并检查 4 个工具是否可发现。Hy3 推理在自动化测试中使用 Fake Analyzer，因此不会消耗真实 API。

## 常见问题

### Server 可以连接，但工具调用报缺少环境变量

工具列表采用延迟配置，因此连接成功不代表 API 配置完整。检查 `HY3_API_KEY` 和 `HY3_BASE_URL` 是否实际传给 MCP 子进程。

### `repository_path must stay inside HY3_WORKSPACE_ROOT`

将 `HY3_WORKSPACE_ROOT` 设置为待审查仓库或其父目录，并确保传入路径解析后位于该目录内。

### selected diff is empty

确认选择的来源存在改动。未暂存改动用 `working_tree`，已 `git add` 的改动用 `staged`。

### Hy3 请求超时

适当提高 `HY3_TIMEOUT`，或减小 `HY3_MAX_DIFF_CHARS`。当前版本只截断大型 diff，尚未实现分片审查。

### 本地 vLLM/SGLang

如果 Hy3 已通过本地兼容服务启动，可以设置：

```bash
export HY3_API_KEY="EMPTY"
export HY3_BASE_URL="http://127.0.0.1:8000/v1"
export HY3_MODEL="hy3"
```

## 安全边界

- 工具只读取 Git diff，不修改文件、不提交代码。
- 仓库路径必须位于 `HY3_WORKSPACE_ROOT` 内。
- Git 命令使用固定参数列表，不执行调用方传入的 Shell 命令。
- 标准 Git diff 中常见 `.env`、私钥和凭据文件 section 会被省略。
- diff 有明确大小上限，截断时会标注。
- 当前过滤不是通用秘密扫描器；发送到远端 API 前仍应确认 diff 不含敏感数据。
- stdout 仅用于 MCP 协议，应用日志必须写入 stderr。
