# Hy3 Code Review MCP Server 用户操作清单

> 本文档只列出必须由项目参与者在外部账号、桌面应用或真实凭据环境中完成的事项。代码实现与自动化部分的当前状态见 [`mcp-project-status.md`](./mcp-project-status.md)。

## 1. 向活动方确认 Hy3 API

这是当前最高优先级。在安装 MCP 客户端前，先向活动组织方确认以下信息：

- Hy3 API Base URL；
- API Key 的申请或领取方式；
- 实际模型名；
- 是否兼容 OpenAI `/v1/chat/completions`；
- `reasoning_effort` 应通过哪个字段传入；
- 调用额度、限流和活动期间有效期；
- 是否允许使用第三方托管 Hy3，还是必须使用活动指定服务。

不要用其他混元模型代替 Hy3，也不要把 API Key 发到聊天、截图、Git 或配置示例中。

## 2. 在本机配置 API

取得信息后，在终端设置环境变量：

```bash
export HY3_API_KEY="<真实 Key，仅保存在本机环境>"
export HY3_BASE_URL="<活动方提供的 Base URL>"
export HY3_MODEL="<活动方提供的模型名>"
export HY3_REASONING_EFFORT="high"
export HY3_WORKSPACE_ROOT="$(pwd)"
```

先检查配置，不发起 API 请求：

```bash
cd mcp_server
.venv/bin/hy3-code-review-mcp --check-config
```

再执行一次真实调用，该操作可能消耗额度：

```bash
.venv/bin/hy3-code-review-smoke-test \
  --diff-file examples/demo-security-bug.diff
```

需要保存的信息：

- 命令是否成功；
- 实际模型名；
- 大致响应时间；
- 返回是否识别 SQL 注入与个人信息日志风险；
- 是否出现不支持的参数或认证错误。

不要保存或分享含 Key 的终端截图。

## 3. 安装两个 MCP 客户端

推荐组合：

1. Cursor；
2. CodeBuddy。

如果 CodeBuddy 因账号或环境无法使用，可安装 Cline 作为第二个真实验证客户端，但仍应保留仓库已有的 CodeBuddy 项目级配置和 CLI 命令，以满足活动文档要求。

客户端可以在 Hy3 冒烟测试通过后再安装，避免把 API 问题误判为 MCP 客户端问题。

## 4. 配置 Cursor

安装项目虚拟环境版本后，在仓库根目录执行：

```bash
mkdir -p .cursor
cp mcp_server/examples/cursor.mcp.json .cursor/mcp.json
export HY3_MCP_COMMAND="$(pwd)/mcp_server/.venv/bin/hy3-code-review-mcp"
```

确保 Cursor 进程能够读取第 2 节设置的 Hy3 环境变量，然后在 Cursor MCP 设置中确认：

- `hy3-code-review` 状态正常；
- 能发现 4 个工具；
- 调用 `review_git_diff` 后返回真实 Hy3 结果。

`.cursor/mcp.json` 已被 Git 忽略，仓库中应只提交 `mcp_server/examples/cursor.mcp.json` 模板。

## 5. 配置 CodeBuddy

选择一种方式。

项目配置文件：

```bash
cp mcp_server/examples/codebuddy.mcp.json .mcp.json
export HY3_MCP_COMMAND="$(pwd)/mcp_server/.venv/bin/hy3-code-review-mcp"
```

或者运行 README 中的 `codebuddy mcp add-json --scope project` 命令。

完成后检查：

```bash
codebuddy mcp list
codebuddy mcp get hy3-code-review
```

项目级 Server 第一次连接时正常完成用户批准，不要通过跳过全部权限检查来绕过审批。

`.mcp.json` 已被 Git 忽略，仓库中应只提交 `mcp_server/examples/codebuddy.mcp.json` 模板。

## 6. 执行两个客户端的验收

每个客户端至少记录：

- 客户端名称和版本；
- MCP Server 连接成功；
- 4 个工具可发现；
- 至少一次 `review_git_diff` 真实调用；
- 输入使用 `examples/demo-security-bug.diff` 或无敏感信息的工作区 diff；
- 结果包含来自 Hy3 的实际分析。

CodeBuddy 额外验证项目级配置或 CLI 添加命令确实可用。

## 7. 录制 Demo

建议录制以下连续流程：

1. 展示客户端中 `hy3-code-review` 已连接；
2. 用户要求审查固定 Demo diff；
3. 客户端选择 `review_git_diff`；
4. 展开工具参数，确认 `source=provided`、`focus=security`；
5. 展示 Hy3 返回的证据、风险和修复建议；
6. 继续调用 `suggest_test_cases`；
7. 展示测试建议。

录制前检查画面中没有：

- API Key；
- `.env` 内容；
- 个人账号、邮箱或不必要的文件路径；
- 其他项目的敏感代码。

完成后将 GIF 或视频链接加入 `mcp_server/README.md`，并把两个客户端的验证结果更新到项目状态、日志和 `HANDOFF.md`。

## 8. 最终 PR 前用户确认

- Demo 可公开访问；
- API 凭据未进入 Git 历史；
- 两个客户端验证记录真实准确；
- PR 的目标仓库为 `Tencent-Hunyuan/Hy3`；
- Base branch 为 `rhinobird2026`；
- Compare branch 为个人 fork 的功能分支。
