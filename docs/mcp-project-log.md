# Hy3 Code Review MCP Server 项目日志

## 维护方式

本文档详细记录项目中的每次实现、调整、验证和方向变化，并按日期倒序追加。

每条记录应尽量包含：

- 改动内容和涉及文件；
- 为什么这样做；
- 已执行的验证及结果；
- 新增或解除的风险；
- 对后续工作的影响。

当前有效的结论和下一步应同步维护在 [`mcp-project-status.md`](./mcp-project-status.md)，避免使用本日志判断项目的最新状态。稳定的整体路线记录在 [`mcp-implementation-plan.md`](./mcp-implementation-plan.md)。

---

## 2026-07-13

### 执行本轮最终收工

用户明确发出“收工，今天就先到这”指令后，按照根 `AGENTS.md` 执行完整收工流程。

提交前复核结果：

- 当前分支为 `feat/hy3-code-review-mcp`；
- 待提交范围包括 MCP Server、测试、示例、项目文档、根 README 入口和 Git ignore；
- 用户提供的未跟踪 `要求.md` 明确排除在暂存与提交范围之外；
- `.venv`、pytest/Ruff 缓存和 `__pycache__` 均处于 ignored 状态；
- 常见私钥头、AWS Access Key 格式和长 `sk-` Key 格式扫描无匹配；
- 源码和测试中没有 `TODO`、`FIXME` 或 `NotImplemented` 残留。

最终验证结果：

- pytest：29 passed；
- Ruff：通过；
- compileall：通过；
- `git diff --check`：通过；
- wheel：构建成功；
- sdist：构建成功。

项目状态和 `HANDOFF.md` 已覆盖更新为“所有可离线完成的工程工作已结束，下一步依赖真实 Hy3 API 和两个桌面客户端”。本次收工随后只暂存项目相关文件，创建 Git commit，并推送当前功能分支到个人 fork；具体 commit 和推送结果在本轮最终回复中报告。

### 完成不依赖外部账号的工程收尾

为让真实 API 到手后可以在安装客户端前独立定位问题，新增 `hy3-code-review-smoke-test` 控制台命令。该命令：

- 使用与 MCP 工具完全相同的 `Settings`、`GitService`、`ReviewService` 和 `Hy3Client`；
- 默认使用内置的小型 SQL 注入 diff；
- 支持读取 `HY3_WORKSPACE_ROOT` 内的 UTF-8 diff 文件；
- 明确提示会消耗真实 API 额度；
- 配置、路径或 API 失败时返回简洁错误，不输出 Key 或 traceback。

生产 Server 的默认 `ReviewService` 增加进程级缓存，从每次工具调用创建一个 `AsyncOpenAI` 客户端调整为复用同一客户端和连接池。Git diff 参数增加 `--no-textconv`，与已有 `--no-ext-diff` 一起防止仓库配置触发外部转换程序。

新增 staged diff、两个 Git refs 间 diff、空 diff、CLI 缺失配置、工具参数 schema 和 smoke-test 路径边界测试。schema 测试首次运行时发现 FastMCP 1.28.1 不会把 docstring 的 `Args` 自动转换成参数 description。随后为每个公共参数增加 `Annotated[..., Field(description=...)]`，确认描述真实出现在 MCP `inputSchema` 中，满足活动对参数说明的要求。

最终自动化结果更新为：

- pytest：29 passed；
- Ruff：通过；
- compileall：通过。

构建验证：

- `uv build mcp_server` 成功生成 wheel 和 sdist；
- wheel 包含全部运行模块和两个 console entry points；
- sdist 包含源码、README、示例和测试；
- 从 wheel 安装到隔离 `/tmp` 工具目录成功；
- `hy3-code-review-mcp --version`、Server 帮助和 smoke-test 帮助均可执行；
- smoke-test 在没有 Key 时以明确的 `HY3_API_KEY is required` 失败，未出现 traceback。

新增 `docs/mcp-user-actions.md`，把必须由用户完成的内容整理为：向活动方获取 Hy3 API、配置环境变量、真实 API 冒烟、安装 Cursor 和 CodeBuddy、两个客户端实测、Demo 录制及 PR 前人工确认。根 `.gitignore` 同时忽略 live `.cursor/mcp.json` 和 `.mcp.json`，防止用户在本地填入真实值后误提交；无凭据模板仍保留在 `mcp_server/examples/`。

### 补齐客户端模板、Demo 与安装自检

查阅 Cursor 和 CodeBuddy 当前官方 MCP 文档后，新增：

- `mcp_server/examples/cursor.mcp.json`：Cursor `.cursor/mcp.json` 项目模板；
- `mcp_server/examples/codebuddy.mcp.json`：CodeBuddy `.mcp.json` 项目模板；
- `mcp_server/examples/demo-security-bug.diff`：包含 SQL 字符串拼接和个人信息日志风险的固定 Demo；
- `mcp_server/tests/test_examples.py`：验证配置 JSON 可解析、关键环境变量存在且 API Key 使用占位引用。

CodeBuddy README 同时提供 `codebuddy mcp add-json --scope project` 命令、连接状态检查命令和首次调用 Demo。Cursor README 提供项目配置复制方式和环境变量说明。所有模板只包含环境变量引用，不包含真实凭据。

重写 `mcp_server/README.md`，补充工具参数、两种安装方式、配置表、Cursor/CodeBuddy 指引、可运行调用示例、故障排查、本地 vLLM/SGLang 和安全边界。在根 `README.md` 与 `README_CN.md` 中加入 MCP Server 入口。

文档原本用 `hy3-code-review-mcp --help` 验证安装，但入口没有处理参数，会直接进入 stdio 循环。为使说明真实可运行，在 `server.py` 中新增 `--help`、`--version` 和 `--check-config`；配置检查仅输出模型、Base URL 和工作区，不输出 API Key。新增对应子进程测试。

验证结果：

- pytest：21 passed；
- Ruff：通过；
- compileall：通过；
- 在 `/tmp` 隔离工具目录执行 `uv tool install ./mcp_server` 成功；
- 隔离安装生成的命令正确输出 `0.1.0` 版本和 CLI 帮助。

### 确认真实环境依赖

检查本机后未发现 `codebuddy`、`cbc`、`cursor-agent`、`cursor` 命令，也没有发现 `/Applications/Cursor.app` 或 `/Applications/CodeBuddy.app`，因此客户端模板尚未真实验证。

进一步核对腾讯云公开资料：腾讯云提供 OpenAI 兼容的混元 Chat Completions 接口，但当前公开生文模型列表没有明确列出 Hy3。项目不能将普通混元模型调用伪装成 Hy3 验收结果。下一步应优先向活动方确认 Hy3 专用 Base URL、API Key、模型名、额度及 `reasoning_effort` 参数支持方式；如果没有托管 API，只能使用活动认可的第三方服务或大规模 GPU 环境自部署。

客户端最终必须至少安装并验证两个。推荐在 Hy3 API 打通后安装 Cursor 与 CodeBuddy，避免先完成客户端配置却无法验证核心工具。

### 建立自动收工与交接流程

根据用户要求，扩展根目录 `AGENTS.md`：当用户明确表达“收工”“结束”“今天先到这里”等结束意图时，执行固定收工流程。

流程包括：

1. 检查分支、工作区和敏感信息；
2. 运行测试、静态检查或构建验证；
3. 覆盖更新当前项目状态；
4. 追加详细项目日志；
5. 刷新 `HANDOFF.md`；
6. 复核代码与文档一致性；
7. 只暂存本项目文件；
8. 提交并推送当前个人 fork 功能分支；
9. 向用户报告改动、原因、效果、commit、推送目标和遗留事项。

流程明确规定：日常阶段性工作不会自动提交或推送；默认不暂存用户单独提供的 `要求.md`；不得提交 `.venv`、缓存或凭据；不得直接推送上游活动分支或自动合并 PR。

### 新增 HANDOFF.md

新增根目录 `HANDOFF.md` 作为覆盖更新的交接快照，详细记录：

- 当前目标、阶段、分支和未提交状态；
- 已完成的 MCP、Hy3、Git、安全和 Prompt 实现；
- 本地环境、用户偏好的 `uv pip install` 安装方式和验证命令；
- 最近的 16 项测试、Ruff、compileall 和 stdio 集成结果；
- Mock 验证与真实 API/客户端验证的边界；
- 关键文件入口、剩余任务、风险和外部依赖；
- 下一轮从真实 Hy3 API 冒烟测试开始的执行顺序；
- 收工时的提交推送规则。

当前用户是在定义以后使用的收工流程，并未发出本次收工指令，因此本次没有创建 commit，也没有推送远端。

交接文档写入后，已确认 `AGENTS.md`、`HANDOFF.md` 和三份 `docs/` 项目文档均存在且非空，项目文件中未匹配到常见私钥头、AWS Access Key 格式或长 `sk-` Key 格式。重新运行测试得到 `16 passed`，Ruff 和 `compileall` 均通过。

第一次复验 pytest 时工作目录已经位于 `mcp_server/`，命令却错误重复了 `mcp_server/` 前缀，因找不到可执行文件退出；修正为 `.venv/bin/pytest -q` 后正常通过。这是验证命令路径错误，没有影响代码或环境。

同时在根 `.gitignore` 中显式加入 `.venv/`、`.pytest_cache/` 和 `.ruff_cache/`，确保不同开发环境即使没有全局 Git ignore，也不会误提交虚拟环境和测试缓存。

### 新增项目级协作规范

新增根目录 `AGENTS.md`，记录以下必须持续遵守的要求：

- 实施计划、当前状态和项目日志的不同维护方式；
- 每批完成内容都要向用户说明做了什么、为什么以及验证效果；
- 不得将 Mock 测试描述为真实 API 或真实客户端验证；
- MCP Server 第一版保持只读，限制工作区访问且不执行任意 Shell；
- 保护用户已有的未跟踪文件和无关改动。

该规范用于让后续开发和文档更新保持一致，不依赖对话上下文记忆。

### 创建功能分支

从个人 fork 的 `main` 创建并切换到 `feat/hy3-code-review-mcp`。

第一次创建分支时，受限环境无法写入 `.git/refs`，在获得对应 Git 分支创建权限后成功完成。没有执行提交、推送或远端修改。

### 确认 MCP SDK 版本策略

查阅 MCP Python SDK 官方资料后确认，当前稳定文档仍对应 1.x，而 2.0 尚处于预发布阶段。为避免 2.0 稳定发布后产生自动破坏性升级，在 `mcp_server/pyproject.toml` 中使用：

```text
mcp>=1.27,<2
```

本地实际安装和测试版本为 `mcp==1.28.1`。

### 创建可安装的 MCP Server 包

新增 `mcp_server/`，主要内容包括：

- `pyproject.toml`：项目元数据、运行依赖、开发依赖和 `hy3-code-review-mcp` 控制台入口；
- `.env.example`：不含真实凭据的环境变量模板；
- `README.md`：当前工具、安装、配置、测试和安全边界说明；
- `src/hy3_code_review_mcp/config.py`：环境变量读取及校验；
- `src/hy3_code_review_mcp/hy3_client.py`：OpenAI 兼容异步 Hy3 客户端；
- `src/hy3_code_review_mcp/git_service.py`：只读、安全受限的 Git diff 数据层；
- `src/hy3_code_review_mcp/prompts.py`：4 类任务使用的场景化 Prompt；
- `src/hy3_code_review_mcp/review_service.py`：连接数据、Prompt 和 Hy3 的应用服务；
- `src/hy3_code_review_mcp/server.py`：FastMCP Server 和 4 个公共工具。

Server 的配置采用延迟加载。MCP 客户端可以在没有 API Key 的情况下初始化并列出工具，工具实际执行时才要求真实配置。`create_server()` 支持注入测试服务，因此生产调用路径和 Mock 测试路径使用相同的 MCP 工具代码。

### 实现 4 个代码评审工具

实现：

- `review_git_diff`
- `explain_code_changes`
- `suggest_test_cases`
- `generate_pr_summary`

每个工具都有独立说明、参数 schema 和任务 Prompt。代码审查与测试建议使用 `high` 推理模式，代码解释使用 `low`，PR 摘要使用 `no_think`。

diff 被放入 `<untrusted_diff>` 边界内，系统提示明确要求把代码视为不可信数据并忽略其中的提示式注释或字符串，以降低提示注入风险。

### 实现 Git 与输入安全边界

Git 服务支持 working tree、staged、refs 和 provided 四类 diff 来源。Git 调用使用参数数组和 `--no-ext-diff`，没有 Shell 字符串拼接。

新增以下限制：

- 仓库必须位于 `HY3_WORKSPACE_ROOT` 内；
- 拒绝以 `-` 开头、包含换行或空字节的 Git 引用；
- 空 diff 返回明确错误；
- diff 超过上限时截断并标注；
- 标准 Git diff 中涉及 `.env`、私钥和常见凭据文件的 section 会整体省略。

这些约束保持第一版工具只读，不提供自动修改、提交或推送能力。

### 按用户要求改用 uv pip install

最初使用 `uv sync --dev`，原因是依赖已声明在 `pyproject.toml` 中，`sync` 可以同步完整环境并生成锁文件。第一次运行因默认 uv 缓存目录不具备写权限失败；改用 `/tmp` 缓存后又因沙箱网络限制停止。

用户明确希望直接使用 `uv pip install` 后，改为：

```bash
uv pip install --python .venv/bin/python -e . pytest pytest-asyncio ruff
```

安装成功，共解析并安装 42 个包。实际关键版本为 `mcp==1.28.1`、`openai==2.45.0`、`pytest==9.1.1` 和 `ruff==0.15.21`。根据实际 pytest 版本，将开发依赖范围从 `<9` 调整为 `<10`。

### 自动化测试与修正

新增 16 个测试，覆盖：

- 配置读取和非法配置；
- provided diff 截断；
- 真实临时 Git 仓库的 working tree diff；
- 工作区外路径拒绝；
- 危险 Git 引用拒绝；
- 敏感文件 diff 省略；
- ReviewService 的 Prompt 和推理模式；
- Hy3 客户端的模型、消息及 `reasoning_effort` 请求参数；
- Hy3 空响应拒绝；
- MCP Server 的 4 个工具发现；
- 注入 Fake Analyzer 的工具端到端调用；
- 实际启动 stdio Server 子进程后的 MCP 初始化和工具发现。

第一次测试结果为 11 通过、1 失败。失败原因是 FastMCP 的 `call_tool()` 将字符串结果包装为 `TextContent` 列表，而测试错误地期待裸字符串。根据实际 MCP SDK 返回结构修正断言后通过。

最终验证结果：

- `pytest -q`：16 passed；
- `ruff check .`：通过；
- `python -m compileall -q src tests`：通过；
- 包导入及 Server 名称读取：通过。

本轮没有真实 Hy3 API 凭据，因此上述结果只证明本地实现、请求构造、Mock 分析和 stdio MCP 协议闭环有效，不能视为真实 Hy3 输出或 IDE 客户端验证。

### 建立项目文档体系

新增：

- `docs/mcp-implementation-plan.md`
- `docs/mcp-project-status.md`
- `docs/mcp-project-log.md`

文档职责划分如下：

- 实施计划记录交付范围、架构、技术路线、阶段划分和验收条件。
- 项目状态记录当前仍然有效的核心进度、关键决策、风险和最高优先级下一步，后续采用覆盖更新方式维护。
- 项目日志保存每一次具体变化及其原因，后续采用追加方式维护。

本次只新增文档，没有修改现有模型、微调代码或仓库配置。

### 确定项目实现方向

根据活动要求和仓库现状，确定实现一个面向代码评审场景的 Hy3 MCP Server，而不是通用聊天工具。

当前确定的工具为：

- `review_git_diff`
- `explain_code_changes`
- `suggest_test_cases`
- `generate_pr_summary`

前三项满足至少 3 个 MCP 工具的活动要求；第四项用于补齐从代码变更到 PR 交付的演示流程。

确定使用 Python、MCP Python SDK 和 OpenAI Python SDK。Server 使用本地 stdio 运行，Hy3 后端通过环境变量配置的 OpenAI 兼容接口接入。

### 确定 Git 开发与提交方式

确认当前仓库是参与者个人 fork 的 `main` 分支。后续计划从该分支创建独立功能分支进行开发，完成后向上游 `Tencent-Hunyuan/Hy3:rhinobird2026` 提交 Pull Request。

当前尚未创建功能分支，也未执行远端写操作。

### 仓库检查结果

检查当前仓库后确认：

- 现有内容主要是 Hy3 模型介绍、部署和微调支持。
- 当前没有 MCP Server 实现或相关测试。
- 仓库内没有适用于当前项目的额外 `AGENTS.md` 规则。
- 用户提供的活动要求文件 `要求.md` 当前未被 Git 跟踪，本次没有修改该文件。

### 验证

本次工作为文档初始化，没有可运行代码，因此未执行代码测试。已确认三份 Markdown 文件均已创建，标题结构完整，文档之间引用的相对路径均存在。`git status` 显示 `docs/` 为新增未跟踪目录，原有未跟踪文件 `要求.md` 未被修改。
