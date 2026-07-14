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

## 2026-07-14

### 选择性合入个人 main，只保留 MCP 交付目录

用户要求将已确认完成的实现合入个人 `main`，但明确禁止把 `AGENTS.md`、项目状态、日志、交接等过程文档写入 `main`，也不希望修改 `main` 原有文件。因此没有执行普通分支 merge；普通 merge 会带入功能分支已有的协作文档和根 README 修改。改为在独立 worktree 中从功能分支提取 `mcp_server/` 的最终树状态，形成内容等价的精简交付提交。

合入前先让交付目录自包含：移除 `mcp_server/README.md` 对外部项目记录文档的链接；新增 `mcp_server/.gitignore`；把推荐 dotenv 位置、Cursor 模板和 CodeBuddy 模板统一为 `mcp_server/.env`，避免为了保护凭据而修改 `main` 原有根 `.gitignore`；新增对应自动化断言。功能分支只提交 MCP 交付改动为 `0b0c4e6`。

在 `/tmp/hy3-main-delivery-20260714` 的独立 `main` worktree 中，只提取并暂存 23 个 `mcp_server/` 文件。重新创建隔离 Python 环境并从该 worktree 安装项目，验证结果为 41 项 pytest 通过、Ruff 通过、compileall 通过、wheel/sdist 构建通过。随后创建 `main` 提交 `d4ba589 feat: add Hy3 code review MCP server`。该提交相对父提交只新增 `mcp_server/`，没有修改 `main` 原有文件，也没有包含任何项目记录或用户文件。当前 `main` 相对 `origin/main` ahead 1，尚未推送。

推送前再次核对提交树：交付所需的包元数据、两个控制台入口、4 个工具、Hy3 客户端、Git 数据层、Prompt、结构化错误、README、dotenv 示例、双客户端配置、固定 Demo diff 和测试均存在；没有构建产物、缓存、真实 `.env`、视频或过程文档。41 项测试、Ruff、compileall、wheel/sdist 和敏感信息模式检查通过后，已将 `d4ba589` 推送到个人 fork `origin/main`。

### 按活动原始要求完成全量验收核对与 PR 文案

重新完整读取根 `要求.md`，逐条核对 SDK、工具数量与描述、Hy3 API、Git 数据源、stdio、凭据配置、双客户端、CodeBuddy 项目配置、一键安装、README、Demo 和目标分支要求。新增 `docs/mcp-requirements-checklist.md`，将每条要求映射到具体实现文件和验证证据，并明确区分仓库内已完成内容与必须由用户在 GitHub PR 页面完成的外部动作。

针对“是否直接提供 MCP Server 包”进行了两级隔离验证：首先从 `mcp_server/` 源码目录运行 `uv tool install ./mcp_server`，确认能安装 35 个运行依赖并生成两个控制台命令；随后构建 wheel 与 sdist，从 wheel 重新安装后确认 `hy3-code-review-mcp --version` 和 `hy3-code-review-smoke-test --help` 均可运行。由此确认 `mcp_server/` 已是可一键安装的标准 Python 包，无需提交构建产物或预先发布 PyPI。根 `.gitignore` 增加 `mcp_server/dist/`，防止可重复生成的包产物误入提交。

更新 `mcp_server/README.md`，修正“客户端待实测”的过期状态，补充包交付方式、构建命令和验收矩阵入口；同步勾选实施计划中已完成的双客户端、CodeBuddy 配置、README 和打包要求。新增 `docs/mcp-pr-description.md`，详细说明 4 个工具、Hy3 接入、Git 安全边界、安装方式、真实/Mock 验证、已知边界及 Demo 占位，可直接用于向 `Tencent-Hunyuan/Hy3:rhinobird2026` 发起 PR。

用户已完成 Cursor 与 CodeBuddy 录屏，本轮按用户要求不处理视频文件。Demo 是否成功附到 PR 和 PR Base branch 是否正确仍属于用户提交阶段的外部检查项。

完成文档与打包调整后重新执行最终技术复核：40 项 pytest 全部通过，Ruff 通过，Python `compileall` 通过，`git diff --check` 通过，wheel 与 sdist 再次成功构建到临时目录。验证没有调用真实 Hy3，不额外消耗 API 额度。

只读获取上游 `Tencent-Hunyuan/Hy3:rhinobird2026`，目标提交为 `8a12d9a`。`git merge-base` 确认该提交正是当前 `feat/hy3-code-review-mcp` 的共同基线，分支历史只额外包含已有 MCP 功能提交，不存在从个人 fork `main` 夹带到活动 PR 的额外历史。该检查只更新本地 `FETCH_HEAD`，没有合并、提交或推送。

### 接受 CodeBuddy 修正后输出并结束迭代调参

结束旧 MCP 子进程后，用户在 CodeBuddy 中再次调用 `suggest_test_cases`。新结果已经体现修正后的策略：

- 单引号用户名在修复后应正常作为数据处理；
- SQL 注入测试断言攻击被阻断而非攻击成功；
- 回归测试要求 `execute` 使用 `?` 与参数元组；
- 汇总同时列出预期安全结果和预修复失败信号；
- 明确声明缺陷相关测试不得断言漏洞可利用。

结果中对 email 日志的敏感性仍不完全严谨，说明 Hy3 单次生成存在能力和措辞波动。用户确认当前结果已经足够展示，不需要为单次输出继续反复调整。收到该决定前，源码已加入一条通用约束：当 diff 新增 email、电话、用户标识或凭据日志时，测试必须断言原始值缺失或被脱敏，不得把记录原始个人信息视为正确行为。此后不再增加针对单个样例的特殊逻辑，也不要求继续消耗额度复跑。

最终验证：40 项测试通过，Ruff、compileall 和 `git diff --check` 通过。Cursor 与 CodeBuddy 双客户端验收正式记为 `2/2`，下一步可以录制 Demo。

### 定位并结束 CodeBuddy 使用的旧 MCP 子进程

用户在 Prompt 修正后再次调用 `suggest_test_cases`，结果仍然建议测试“确认未参数化”和“证明注入可行”。进一步检查本机进程发现两个 `hy3-code-review-mcp` 分别启动于 17:19 和 17:24，均早于安全测试 Prompt 修正；因此这次调用实际不能证明新 Prompt 无效，而是 CodeBuddy 仍复用了旧 Python 进程。

完成以下处理：

- 确认 editable 安装实际指向当前仓库的 `prompts.py`，本地新 Python 进程能够加载安全策略；
- 进一步禁止任何通过测试断言攻击成功、安全控制缺失或敏感信息暴露；
- 要求每个缺陷测试同时写明安全预期和修复前失败信号；
- 要求新输出以 `Test target: corrected implementation (secure-post-fix-v1).` 开头，作为可见版本证据；
- 扩充 Prompt 回归断言，40 项测试与 Ruff 再次通过；
- 安全结束两个旧 MCP 子进程并确认不再存活。Cursor/CodeBuddy 会在下次调用时按项目配置自动启动新进程。

下一步在 CodeBuddy 复跑同一工具；只有出现 `secure-post-fix-v1` 且测试断言面向修复后安全行为，才能作为最终 Demo 输出。

### CodeBuddy 真实调用通过并修正安全测试断言方向

用户提供 CodeBuddy 调用反馈和界面截图，确认：

- CodeBuddy 成功获取 `hy3-code-review` Server 与 `suggest_test_cases` 工具；
- 工具运行状态为成功，结果明确来自 MCP Server；
- 输出覆盖正常行为、边界、失败与安全风险、回归测试；
- 输出同时识别 f-string SQL 注入和日志记录邮箱造成的敏感信息泄露。

至此 Cursor 与 CodeBuddy 两个不同 MCP 客户端均有真实工具调用证据，核心客户端验收达到 `2/2`。

审阅真实输出时发现部分建议方向不安全：例如测试“确认 SQL 被注入”以及“确认新实现不再使用参数化查询”，会把已知漏洞固化为应通过的回归行为。为此更新 `tests` 场景 Prompt，明确：

- 缺陷测试以修复后的正确或安全行为为通过条件；
- 不得把脆弱或错误行为写成通过的回归契约；
- 负向测试可以证明修复前问题，但必须标注修复前失败、修复后通过，并让断言强制安全结果。

新增 Prompt 回归测试。验证结果由 39 项提升为 40 项，pytest 与 Ruff 均通过。CodeBuddy 当前截图证明的是修正前真实调用；正式 Demo 前需要刷新或重启 MCP Server 并复跑，确认新 Prompt 的真实输出方向正确。

### Cursor 真实审查与结构化错误验收通过

用户提供两张 Cursor Agent 调用结果截图，确认 Cursor 客户端的真实调用链已经打通：

- Agent 读取固定 `demo-security-bug.diff`，发现并调用 `review_git_diff`；
- 工具参数明确显示 `source="provided"`、`focus="security"`、`language="Chinese"`；
- Hy3 返回中文安全审查报告，并以 `app/users.py` 和 `find_user` 变更作为证据识别严重 SQL 注入问题；
- 对空 staged diff 的调用显示失败状态，并完整展示 `EMPTY_DIFF`、原始消息、建议操作和 `retryable=false`；
- 错误结果没有 Python traceback，证明 Cursor 能正确呈现 Server 的 MCP 结构化错误。

因此 Cursor 的连接、工具发现、真实 Hy3 成功调用和错误路径均已验收通过。下一步只需在 CodeBuddy 中完成连接、工具发现和至少一次真实调用，即可形成两个不同 MCP 客户端的核心验收证据。

### Cursor 连接与四工具发现验收通过

用户提供 Cursor MCP 页面截图，确认：

- `hy3-code-review` 显示绿色状态并处于启用状态；
- Cursor 使用预期的本地虚拟环境控制台命令启动 Server；
- `review_git_diff`、`explain_code_changes`、`suggest_test_cases`、`generate_pr_summary` 四个工具全部可见。

这证明 Cursor 已成功读取项目配置、启动 stdio Server、完成 MCP 初始化和工具发现。尚不能据此认定 Cursor 真实 Hy3 调用已经通过；下一步需要使用固定 Demo diff 调用 `review_git_diff`，再使用空 staged diff 验证 `EMPTY_DIFF` 结构化错误。

### 安装并准备 Cursor 与 CodeBuddy CN 本机验收环境

用户确认已经安装 Cursor 和 CodeBuddy。检查发现两个 macOS GUI 应用均存在，但没有安装对应终端 CLI；GUI 足以完成本次活动的双客户端 Demo。

完成以下本机配置：

- 生成 `.cursor/mcp.json`，供 Cursor 读取项目级 stdio MCP Server；
- 生成根 `.mcp.json`，供 CodeBuddy CN 读取项目级 MCP Server；
- 两份配置使用绝对 Server、根 `.env` 与工作区路径，避免从 Dock 启动时无法继承终端变量；
- 配置没有包含真实 API Key，且与根 `.env` 一样均通过 Git ignore 检查；
- JSON 格式检查通过；
- 已分别用 Cursor 和 CodeBuddy CN 打开当前 Hy3 项目。

下一步必须由用户在 GUI 中完成项目/MCP 首次信任，随后确认连接状态、4 个工具发现、固定 Demo diff 的真实调用以及空 diff 的结构化错误展示。

### 加强 MCP 工具描述、只读注解与结构化错误

根据活动评审建议与用户确认，继续保持本地 stdio、4 个工具、只读开源实现，不引入远程 SSE、动态工具发现或付费分层。本轮专注增强 MCP 客户端实际使用体验：

- 四个工具说明新增适用场景、相邻工具选择、预期 Markdown 内容和不会执行的操作；
- 参数 schema 进一步说明 4 类 diff 来源、字段依赖关系和敏感内容边界；
- 四个工具声明 `readOnlyHint=true`、`destructiveHint=false`、`idempotentHint=true`；
- 新增统一错误结果模块，失败时设置 MCP `isError=true`，文本 JSON 与 `structuredContent` 同时提供 `code`、`message`、`suggested_action` 和 `retryable`；
- Git 错误细分为空输入、空 diff、工作区越界、无效仓库/引用、Git 失败、超时和不可执行；
- Hy3 错误细分为认证、限流、连接、超时、服务端、普通 API 和无效响应；
- 未知异常不会把内部异常内容直接暴露给客户端。

新增 MCP 直接调用和真实 stdio 子进程错误测试，并补充 Git 超时及 Hy3 HTTP 状态分类测试。验证结果：39 项测试通过，Ruff 通过。至此核心 MCP 工具已具备进入 Cursor 和 CodeBuddy 真实客户端验收的条件。

### 新 TokenHub Key 与 `hy3` 模型真实冒烟验证通过

用户在根 `.env` 中更新了 API Key 和模型字段。验证过程未打印、记录或提交任何 Key 内容：

- `hy3-code-review-mcp --check-config` 通过，确认当前模型为 `hy3`、Base URL 为 TokenHub `/v1` 地址、工作区配置有效；
- 使用内置安全缺陷 diff 发起一次真实 `hy3-code-review-smoke-test`，请求成功返回；
- Hy3 准确识别了参数化查询被改成 f-string 后引入的 SQL 注入漏洞，给出了文件/代码证据、影响、置信度和恢复参数化查询的建议；
- 真实接口接受当前 `chat_template_kwargs.reasoning_effort=high` 请求结构。

此前的 TokenHub `401002` 认证阻塞已解除。后续自动化仍使用 Fake Analyzer，真实额度只用于另外 3 个工具的小范围输出检查和两个 MCP 客户端验收。

### 规范化本地 dotenv 并增加显式加载支持

用户将真实 Hy3 配置放入根 `.env`，初始键名为小写 `apikey`、`model`、`base_url`，文件权限为 `644`，且未被 Git ignore。处理过程中从未打印或写入日志任何实际值。

完成以下安全调整：

- 键名机械规范化为 `HY3_API_KEY`、`HY3_MODEL` 和 `HY3_BASE_URL`；
- 文件权限收紧为 `600`；
- 根 `.gitignore` 增加 `.env` 和 `.env.*`，保留 `.env.example`；
- `pyproject.toml` 将 `python-dotenv` 声明为直接依赖；
- `Settings.from_env()` 支持通过显式 `HY3_ENV_FILE` 读取 dotenv，进程环境变量覆盖文件同名值；
- Cursor 和 CodeBuddy 模板改为传递 `.env` 路径，不再分别传递真实配置字段；
- 增加文件加载、环境覆盖和缺失文件测试。

验证结果：32 项测试通过，Ruff 通过，真实 `.env` 配置检查通过。

### TokenHub 真实接口诊断

初始 Base URL 是缺少 scheme 的纯域名，规范化为用户确认的 `https://tokenhub.tencentmaas.com/v1`。在允许外部网络的环境中调用后，DNS、TLS 和 Chat Completions 路由均可达，服务返回 HTTP 401。

进一步读取脱敏错误信息，得到 TokenHub 错误码 `401002`：API Key 不存在或签名验证失败。安全结构检查确认当前 Key：

- 非空且无空格；
- 以标准 `sk-` 开头；
- 不是 `sk-tp-` Token Plan Key；
- 没有误带 `Bearer `；
- 不是包含 `***` 的脱敏副本。

模型配置为官方支持的 `hy3-preview`。因此当前问题不在 dotenv 文本格式、Base URL 或模型名，而在 Key 的来源、状态、账号/站点或访问权限。下一步需要用户从 TokenHub API Key 管理页重新复制或创建启用状态的 Key，并确保访问范围包含 Hy3。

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
