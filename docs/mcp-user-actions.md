# Hy3 Code Review MCP Server 用户操作清单

> 本文档只列出必须由项目参与者在外部账号、桌面应用或真实凭据环境中完成的事项。代码实现与自动化部分的当前状态见 [`mcp-project-status.md`](./mcp-project-status.md)。TokenHub 真实冒烟调用已经通过。

## 1. 保护当前 TokenHub API Key

当前使用：

```dotenv
HY3_BASE_URL=https://tokenhub.tencentmaas.com/v1
HY3_MODEL=hy3
```

当前 Key 已通过配置检查和真实推理调用。继续将其只保存在根 `.env`，保持文件权限 `600`，不要写入客户端模板或提交到 Git。

不要把 API Key 发到聊天、截图、Git 或配置示例中。

## 2. 在本机配置 API

需要再次手工验证时，在终端设置环境变量：

```bash
export HY3_ENV_FILE="$(pwd)/.env"
```

先检查配置，不发起 API 请求：

```bash
cd mcp_server
HY3_ENV_FILE="$(pwd)/../.env" .venv/bin/hy3-code-review-mcp --check-config
```

再执行一次真实调用，该操作可能消耗额度：

```bash
HY3_ENV_FILE="$(pwd)/../.env" .venv/bin/hy3-code-review-smoke-test \
  --diff-file examples/demo-security-bug.diff
```

真实冒烟已经成功。后续重新验证时只保存：

- 命令是否成功；
- 实际模型名；
- 大致响应时间；
- 返回是否识别 SQL 注入与个人信息日志风险；
- 是否出现不支持的参数或认证错误。

不要保存或分享含 Key 的终端截图。

## 3. 两个 MCP 客户端验收已完成

当前已安装：

1. Cursor；
2. CodeBuddy CN IDE。

如果 CodeBuddy 因账号或环境无法使用，可安装 Cline 作为第二个真实验证客户端，但仍应保留仓库已有的 CodeBuddy 项目级配置和 CLI 命令，以满足活动文档要求。

本机项目级配置已经生成并被 Git 忽略。Cursor 与 CodeBuddy 的连接、工具发现和真实调用均已完成，不需要再安装其他客户端。

## 4. 配置 Cursor

状态：已完成。Cursor 已确认 Server 绿色连接、4 个工具发现、真实 `review_git_diff` 调用和 `EMPTY_DIFF` 结构化错误展示。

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

状态：已完成。CodeBuddy 已获取 Server 工具并成功调用 `suggest_test_cases`；新进程复跑结果已将 SQL 注入测试改为阻断攻击、参数化查询和修复后安全结果，可以用于 Demo。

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

## 6. 两个客户端验收记录

每个客户端至少记录：

- 客户端名称和版本；
- MCP Server 连接成功；
- 4 个工具可发现；
- 至少一次 `review_git_diff` 真实调用；
- 输入使用 `examples/demo-security-bug.diff` 或无敏感信息的工作区 diff；
- 结果包含来自 Hy3 的实际分析。

CodeBuddy 已使用项目级配置发现并调用 Server；仓库同时保留 CLI 添加命令供其他用户复现。

## 7. 将已录制 Demo 附到 PR

Cursor 与 CodeBuddy 录屏已经完成。按当前用户指令不在仓库内处理视频；创建 GitHub PR 时，将两段视频拖入 PR 描述的 Demo 部分或提供可公开访问的链接。

现有录屏应覆盖以下流程：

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

PR 提交后如获得稳定的公开链接，可以再将链接补入 `mcp_server/README.md`；不要把原始大视频直接提交到 Git 历史。

## 8. 最终 PR 前用户确认

- Demo 可公开访问；
- API 凭据未进入 Git 历史；
- 两个客户端验证记录真实准确；
- PR 的目标仓库为 `Tencent-Hunyuan/Hy3`；
- Base branch 为 `rhinobird2026`；
- Compare branch 为个人 fork 的 `main`；精简交付提交 `d4ba589` 已推送。
