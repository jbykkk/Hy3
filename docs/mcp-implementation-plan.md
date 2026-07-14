# Hy3 Code Review MCP Server 实施计划

## 1. 文档目的

本文档定义“Build an MCP Server powered by Hy3”犀牛鸟活动 Issue 的实现路线、交付范围和验收标准。它用于指导开发，原则上只在项目目标、架构或里程碑发生变化时更新。

与本文档配套的文档：

- [`mcp-project-status.md`](./mcp-project-status.md)：描述当前最重要的进展、决策、风险与下一步，会持续覆盖更新。
- [`mcp-project-log.md`](./mcp-project-log.md)：按时间顺序追加每次具体改动、验证和调整。

## 2. 项目目标

开发一个面向代码评审场景的本地 MCP Server，将 Hy3 的推理能力封装为可被 Cursor、CodeBuddy、WorkBuddy、Cline 等 MCP 客户端直接调用的工具。

最终产物需要满足以下要求：

- 使用 MCP Python SDK 实现，并通过本地 stdio 传输运行。
- 至少暴露 3 个描述清晰的工具，本项目计划实现 4 个。
- 核心分析和生成任务由 Hy3 完成。
- 支持读取 Git diff，并在必要时读取受限的本地代码上下文。
- API 地址、API Key、模型名等配置全部通过环境变量传入。
- 支持一键安装或启动。
- 在至少两个 MCP 客户端中完成真实调用验证。
- 提供完整 README、客户端配置示例和 Demo 视频或 GIF。
- 从个人 fork 的功能分支向上游 `Tencent-Hunyuan/Hy3:rhinobird2026` 提交 Pull Request。

## 3. 产品范围

### 3.1 计划实现的工具

#### `review_git_diff`

审查 Git diff 或调用方直接提供的 diff，输出：

- 问题位置和证据；
- 严重级别；
- 影响分析；
- 修复建议；
- 总体风险和审查结论。

计划支持工作区未提交改动、暂存区、两个 Git 引用之间的差异以及直接传入 diff。

#### `explain_code_changes`

解释代码变更的目的和影响，包括：

- 按文件概括变更；
- 数据流或控制流变化；
- 接口和兼容性影响；
- 潜在回归范围；
- 证据不足时明确指出未知信息。

#### `suggest_test_cases`

根据代码改动生成：

- 正常流程测试；
- 边界条件；
- 异常流程；
- 回归测试点；
- 安全测试点；
- 可选的测试代码建议。

#### `generate_pr_summary`

根据 diff 和可选提交信息生成：

- PR 标题建议；
- 背景和主要改动；
- 风险说明；
- 验证建议；
- Reviewer 重点检查项。

前三个工具构成活动要求的最低交付范围，第四个工具用于形成更完整的代码评审工作流。

### 3.2 暂不包含的范围

- 训练或微调 Hy3。
- 在仓库内托管 Hy3 模型权重。
- 提供公网 MCP 服务。
- 自动修改、提交或推送用户代码。
- 自动创建外部 Pull Request。
- 执行任意由调用方拼接的 Shell 命令。
- 构建完整的代码托管平台机器人或 Web UI。

## 4. 总体架构

```text
Cursor / Cline / CodeBuddy / WorkBuddy
                  │
                  │ MCP over stdio
                  ▼
       Hy3 Code Review MCP Server
          │         │          │
          │         │          └── 输入校验、路径限制、结果格式化
          │         └───────────── Git diff / 受限文件上下文
          └─────────────────────── 场景化 Prompt
                  │
                  │ OpenAI-compatible Chat Completions
                  ▼
                 Hy3
```

MCP 客户端负责理解用户意图并选择工具；MCP Server 负责安全地收集代码上下文、调用 Hy3 并返回结构化结果。Git 和文件系统只提供事实数据，核心语义判断由 Hy3 完成。

## 5. 技术方案

### 5.1 技术栈

- Python 3.11 或更高版本；
- MCP Python SDK，优先采用其 FastMCP 高层接口；
- OpenAI Python SDK，用于连接 Hy3 的 OpenAI 兼容接口；
- Pydantic 和 Python 类型标注，用于配置和工具输入建模；
- `pathlib` 和受控的 `subprocess` 参数列表，用于路径处理和 Git 读取；
- pytest，用于单元测试与集成测试；
- `pyproject.toml`，用于打包和控制台入口；
- `uv` / `uvx` 作为推荐安装运行方式，同时保留 `pip` 安装方式。

### 5.2 配置设计

计划支持以下环境变量：

```dotenv
HY3_API_KEY=
HY3_BASE_URL=
HY3_MODEL=hy3
HY3_ENV_FILE=
HY3_REASONING_EFFORT=high
HY3_TIMEOUT=120
HY3_MAX_DIFF_CHARS=120000
HY3_WORKSPACE_ROOT=
```

配置层需要做到：

- 不在源码、测试、客户端配置或 Demo 中写入真实凭据；
- 支持通过显式 `HY3_ENV_FILE` 加载未纳入版本控制的 dotenv 文件，进程环境变量优先；
- 允许连接活动提供的 API 或本地 vLLM/SGLang OpenAI 兼容服务；
- 在缺少必需配置时返回明确、可操作的错误；
- 允许测试注入模拟 Hy3 客户端。

### 5.3 Hy3 调用策略

- 代码审查和测试设计默认使用 `reasoning_effort=high`。
- 代码解释和 PR 摘要可使用 `low` 或 `no_think`，具体以实际效果测试为准。
- 每种工具维护独立的场景化 Prompt。
- 要求模型只基于提供的 diff 与上下文判断，不虚构文件、函数和行号。
- 对确定缺陷、潜在风险和缺失信息进行明确区分。
- 返回适合 MCP 客户端展示的结构化 Markdown；内部保留统一结果模型，便于后续扩展 JSON 输出。

### 5.4 Git 与文件访问策略

- Git 命令使用固定可控的参数列表，不执行调用方传入的命令字符串。
- 默认只访问配置的工作区根目录。
- 对解析后的路径执行工作区边界检查，拒绝目录穿越和工作区外访问。
- 默认拒绝读取 `.env`、凭据、私钥等敏感文件。
- 跳过二进制文件、生成文件和超过限制的大文件。
- 对大型 diff 进行显式截断或分片，并在结果中说明上下文是否完整。

## 6. 计划目录结构

```text
mcp_server/
├── README.md
├── pyproject.toml
├── .env.example
├── src/
│   └── hy3_code_review_mcp/
│       ├── __init__.py
│       ├── server.py
│       ├── config.py
│       ├── hy3_client.py
│       ├── git_service.py
│       ├── prompts.py
│       └── models.py
├── tests/
│   ├── test_config.py
│   ├── test_git_service.py
│   ├── test_tools.py
│   └── test_hy3_client.py
└── examples/
    ├── cursor.json
    ├── cline.json
    └── codebuddy.json
```

实现过程中可以根据 SDK 接口和模块复杂度调整文件划分，但保持 MCP 层、Hy3 调用层、数据访问层和 Prompt 层职责分离。

## 7. 实施阶段

### 阶段 1：仓库与项目骨架

- 从个人 fork 的 `main` 创建功能分支，建议命名为 `feat/hy3-code-review-mcp`。
- 创建 `mcp_server/` 独立 Python 包。
- 配置 `pyproject.toml`、控制台入口和 `.env.example`。
- 实现最小 stdio MCP Server 并验证能够启动及列出工具。

完成标志：从干净环境安装后，可以通过一条命令启动 Server，MCP Inspector 能发现工具。

### 阶段 2：Hy3 API 客户端

- 实现环境变量配置模型。
- 封装 OpenAI 兼容 Chat Completions 调用。
- 支持模型名、Base URL、推理模式和超时配置。
- 处理认证、限流、超时、网络故障和空响应。
- 为测试提供依赖注入或 Mock 接口。

完成标志：Mock 测试覆盖主要响应和错误路径，并能使用真实 Hy3 接口完成一次冒烟调用。

### 阶段 3：Git 与本地上下文层

- 支持读取 working tree、staged diff 和引用间 diff。
- 支持直接传入 diff。
- 实现仓库校验、路径边界、敏感文件和大小限制。
- 处理空 diff、二进制文件、非 Git 仓库和无效引用。

完成标志：单元测试覆盖主要来源和安全边界，不依赖真实用户仓库状态。

### 阶段 4：MCP 工具与 Prompt

- 实现 4 个 MCP 工具及清晰的输入 schema 和说明。
- 工具说明明确使用场景、相邻工具选择、预期输出，并声明只读、非破坏和幂等注解。
- 为每个工具编写独立 Prompt。
- 测试建议必须以修复后的正确/安全行为为通过条件，不得把 diff 中暴露的漏洞固化为回归契约。
- 统一输出格式、错误信息和截断提示；失败结果使用 `isError=true`，包含稳定错误码、修复建议和可重试标记。
- 检查代码内容中的提示注入风险，确保代码只作为待分析数据处理。

完成标志：4 个工具均可通过 MCP 调用，并由 Mock Hy3 返回可验证结果。

### 阶段 5：测试与质量保障

- 配置格式化、静态检查和 pytest。
- 完成配置、Git 服务、Prompt、Hy3 客户端和工具测试。
- 增加 stdio MCP 集成测试。
- 确认日志只写入 stderr，不污染 MCP 的 stdout。
- 使用真实 Hy3 API 对小型、空白、超长和含问题 diff 进行冒烟测试。

完成标志：自动化检查通过，真实 API 的核心工具调用成功且输出引用真实代码证据。

### 阶段 6：客户端验证

- 首选 Cursor 和 CodeBuddy / WorkBuddy 作为两个验证客户端。
- Cline 作为兼容性验证或备用客户端。
- 验证连接、工具发现、工具调用和结果展示。
- 保存项目级配置、CLI 命令、示例问题和必要截图。

完成标志：至少两个客户端真实调用成功；CodeBuddy / WorkBuddy 若纳入验收，则提供其项目级配置或 CLI 添加命令。

### 阶段 7：文档、打包和 Demo

- 完成 MCP Server README。
- 在仓库根 README 增加入口。
- 验证 `uvx` 或等效的一键安装启动方式。
- 录制从用户提问到工具调用及返回结果的 Demo 视频或 GIF。
- 执行敏感信息检查和干净环境安装测试。

完成标志：新用户仅依据 README 可以完成安装、配置和首次调用，Demo 不包含真实凭据。

### 阶段 8：提交 Pull Request

- 推送个人 fork 的功能分支。
- PR 的上游目标仓库选择 `Tencent-Hunyuan/Hy3`。
- Base branch 选择 `rhinobird2026`。
- Compare branch 选择个人 fork 中的功能分支。
- 在 PR 描述中附功能清单、测试结果、两个客户端验证和 Demo。

## 8. 测试策略

### 单元测试

- 环境变量与缺失配置；
- 工作区路径解析和越界拒绝；
- Git diff 的不同来源；
- 空 diff、超长 diff、二进制 diff；
- Prompt 构造和输入边界；
- Hy3 响应解析及异常映射；
- 工具输出格式。

### MCP 集成测试

- stdio Server 正常启动和退出；
- 工具列表及参数 schema 正确；
- 每个工具可以通过 MCP 完成端到端调用；
- stdout 不包含非协议输出；
- 错误以 `isError=true` 和机器可读结构返回，包含稳定错误码、修复建议和可重试标记；

### 真实场景验证

- 有明确缺陷的示例 diff；
- 仅重构、没有明显缺陷的 diff；
- 多文件 diff；
- 超过单次上下文限制的 diff；
- Cursor 与第二个客户端中的真实工具调用。

## 9. 验收清单

- [x] 从个人 fork 的功能分支开发并可向上游活动分支发起 PR。
- [x] MCP Python Server 可通过 stdio 启动。
- [x] 至少 3 个工具可用，当前实现为 4 个。
- [x] 所有核心工具均通过统一 Hy3 客户端发起推理请求，TokenHub 真实冒烟调用已通过。
- [x] API Key、地址和模型名通过环境变量配置。
- [x] 支持 Git diff 和受限的本地仓库访问。
- [x] 具备路径、常见敏感文件和输入大小保护。
- [x] 单元测试和 MCP stdio 集成测试通过。
- [x] 支持通过 `uv tool install ./mcp_server` 或 `uv pip install -e .` 安装并以控制台命令启动；wheel 与 sdist 构建验证通过。
- [x] Cursor 与 CodeBuddy 两个 MCP 客户端验证通过。
- [x] 提供 CodeBuddy 项目级配置和 CLI 添加命令。
- [x] README 包含安装、配置、调用示例和故障排查。
- [ ] Demo 视频或 GIF 已加入文档。
- [ ] PR 目标为上游 `rhinobird2026`。

## 10. 文档维护规则

- 本实施计划记录目标和路线。只有范围、架构、工具设计或里程碑变化时才修改。
- 项目状态文档只保留当前仍然有效的信息；过期状态应被替换，不追加成流水账。
- 项目日志按日期倒序追加，详细记录文件、行为、验证结果、决策原因和待办变化。
- 任何影响交付范围、接口、安全边界或客户端兼容性的决定，都必须同时更新项目状态和项目日志。
