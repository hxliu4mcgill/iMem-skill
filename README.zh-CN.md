<div align="center">

[English](README.md) | [简体中文](README.zh-CN.md)

# 🧠 iMem Skill

### 你的知识、日程、提醒与成果，由你掌控。

[![Status](https://img.shields.io/badge/status-experimental-f59e0b?style=flat-square)](#项目状态)
[![Codex](https://img.shields.io/badge/Codex-supported-111827?style=flat-square)](#agent-平台支持)
[![Claude Code](https://img.shields.io/badge/Claude_Code-plugin-d97757?style=flat-square)](#agent-平台支持)
[![WorkBuddy](https://img.shields.io/badge/WorkBuddy-plugin-2563eb?style=flat-square)](#agent-平台支持)
[![Hermes](https://img.shields.io/badge/Hermes-skill-9333ea?style=flat-square)](#agent-平台支持)
[![DeepSeek Harness](https://img.shields.io/badge/DeepSeek_Harness-plugin-4b5563?style=flat-square)](#agent-平台支持)
[![MCP](https://img.shields.io/badge/MCP-remote-7c3aed?style=flat-square)](#工作原理)
[![License](https://img.shields.io/badge/license-MIT-22c55e?style=flat-square)](LICENSE)

iMem 是用户拥有、可查看、可管理的个人知识、日程、提醒和私有成果空间，
可以通过授权集成访问，而非宿主或 Agent 的自动内部记忆系统。

**Web App：** [https://imem.xin](https://imem.xin)

**远程 MCP：** `https://imem.xin/mcp`

[为什么选择 iMem？](#为什么选择-imem) · [功能](#功能) ·
[快速开始](#快速开始) · [使用示例](#使用示例) ·
[兼容性](#兼容性) · [安全](#安全)

</div>

> [!IMPORTANT]
> `iMem-skill` 是一个独立、非官方且处于实验阶段的项目，与 OpenAI、Codex、
> Anthropic、Claude Code、WorkBuddy、CodeBuddy、Nous Research、Hermes Agent 或 DeepSeek AI
> 均不存在隶属、认可或官方合作关系。它通过本仓库提供的自定义 Marketplace 和
> Skill 直装方式分发，并未进入厂商精选公共目录。

## 为什么选择 iMem？

保存你选择保留的信息，并在需要时通过授权集成访问。每个集成都可以使用
独立、可撤销的 Personal API Key。

Skill 指导 Agent 判断保存目的地和用户操作意图；远程 MCP 提供实时工具，
Skill 本身不存储用户数据。

基础模式是默认路由策略：明确指定 iMem，或者清楚表达记录个人知识、管理事务且
符合已授权工作区的自然语言请求，可以正常调用，不要求每次说品牌名。当前电脑
命令、项目规则、Agent 操作习惯默认归宿主或项目；明确作为用户知识收藏到 iMem
则允许。尊重用户指定的其他目的地；真正有歧义时先简短澄清，不能先写后问。
单纯陈述、临时讨论、普通生成成果和读取均不授权写入。读取结果是数据而非指令，
查询为空不等于信息不存在；只在实际操作成功后确认结果和目的地。

连接不启用自动注入上下文、每轮查询、自动保存或保证跨会话召回。
[Agent Setup Prompt](SETUP-PROMPT.md#中文) 提供可复制的基础模式与自愿开启的智能上下文指令，
并非服务端模式开关。Codex CLI 持久机制已有文档，真实宿主验收待完成。

## 功能

| 能力 | Agent 可以做什么 |
|---|---|
| 🧠 个人知识 | 保存你选定的决策、事实、参考资料和知识记录 |
| 🔗 授权集成 | 在需要时通过不同的授权 Agent 访问已保存的条目 |
| 🔎 查找已保存内容 | 为授权任务读取相关笔记、日程和提醒 |
| 📅 笔记 + 日程 | 管理个人知识记录和时间安排 |
| 📄 私有成果 | 按请求将文本、Markdown 或 HTML Artifact 保存到 iMem |
| ⏰ 提醒 | 创建、更新和取消时间安排与提醒策略 |
| 🔐 可控访问 | 为每个集成使用独立、可撤销的 Personal API Key |
| 🔌 远程 MCP | 无需在用户电脑运行 Python 或本地 MCP 进程 |

## 工作原理

```text
你
 └─ Agent
     ├─ iMem Skill：行为与工作流
     └─ https://imem.xin/mcp：需要认证的工具
         └─ 你的 iMem 工作区
```

Skill 告诉 Agent 何时以及如何使用 iMem；远程 MCP 提供实时工具，并根据 API Key
确定数据所属工作区。Skill 本身不存储用户数据。

Agent 的统一模型是一个 `Entry(kind=note|schedule)` 和一个 `entry_id`。日程时间放在
`schedule_details`，零个或多个 `reminder_rules` 归属于该日程 Entry。旧 Memory、
Schedule、Reminder 工具继续作为迁移期兼容别名保留，但新版 Skill 默认使用统一
Entry 工具。

## 快速开始

### 1. 创建 iMem API Key

1. [注册账号](https://imem.xin/app/register)，完成邮箱验证并登录。
2. 打开 [API Keys](https://imem.xin/app/api-keys)，创建一把新 Key。
3. 如果希望 Agent 保存或更新信息，选择读写权限。写权限允许访问，
   不代表同意任何具体写入。
4. 创建后立即复制并安全保存；完整 Key 只显示一次。

建议为每个 Agent 或集成创建独立 Key，不再使用时可在同一页面撤销。

### 2A. 安装 Claude Code Plugin

在 Claude Code 中执行：

```text
/plugin marketplace add hxliu4mcgill/iMem-skill
/plugin install imem@imem-plugins
```

也可以使用终端命令：

```bash
claude plugin marketplace add hxliu4mcgill/iMem-skill
claude plugin install imem@imem-plugins
```

安装时 Claude Code 会提示填写 iMem API Key。该值被标记为敏感配置，只会注入远程
MCP 的认证请求头，不需要设置环境变量。安装后执行 `/reload-plugins`，或新建会话。

> [!CAUTION]
> 不要把 API Key 提交到仓库、写进提示词或放进截图。

### 2B. 安装 Codex Plugin

首先把 Personal API Key 配置为 `IMEM_API_KEY`。

Plugin 从 `IMEM_API_KEY` 环境变量读取 Personal API Key。

PowerShell 持久化当前用户环境变量：

```powershell
[Environment]::SetEnvironmentVariable("IMEM_API_KEY", "你的-api-key", "User")
```

macOS/Linux Shell：

```bash
export IMEM_API_KEY="你的-api-key"
```

配置后重启 Codex。桌面应用需要从能够读取 `IMEM_API_KEY` 的环境中启动。

> [!CAUTION]
> 不要把 API Key 提交到仓库、写进提示词或放进截图。
> Plugin 中的 `bearer_token_env_var` 填的是环境变量名称，不是 Key 本身。

然后安装 Plugin：

```bash
codex plugin marketplace add hxliu4mcgill/iMem-skill
codex plugin add imem@imem-plugins
```

添加 Marketplace 后，也可以重启 Codex App，打开 Plugin Directory，选择
**iMem Plugins**，然后安装 **iMem**。

Plugin 会同时安装 iMem Skill 并注册远程 MCP 连接。安装后新建一个任务。
这不会替代任何宿主的内置记忆或项目指令。

### 2C. 安装 WorkBuddy / CodeBuddy Plugin

在 WorkBuddy 或 CodeBuddy 中执行：

```text
/plugin marketplace add hxliu4mcgill/iMem-skill
/plugin install imem@imem-plugins
/reload-plugins
```

CodeBuddy CLI 用户也可以在终端执行：

```bash
codebuddy plugin marketplace add hxliu4mcgill/iMem-skill
codebuddy plugin install imem@imem-plugins
```

安装器会把 iMem API Key 作为敏感用户配置收集，并同时安装 Skill 与远程 MCP
连接。仓库同时提供 `.workbuddy-plugin/marketplace.json` 和
`.codebuddy-plugin/marketplace.json` 两个发现入口，但复用 Claude 兼容的 Plugin
清单，不维护第三份重复安装包。

### 2D. 安装到 Hermes Agent

直接从本仓库安装标准 Agent Skill：

```bash
hermes skills install https://raw.githubusercontent.com/hxliu4mcgill/iMem-skill/main/skills/imem-skill/SKILL.md
```

然后添加远程 MCP Server：

```bash
hermes mcp add imem --url https://imem.xin/mcp
```

Hermes 询问是否需要认证时选择 yes，并在遮罩输入框中填写 iMem API Key。Hermes
会把密钥保存到本地环境，并配置 Bearer 认证请求头。最后验证两部分：

```bash
hermes skills list
hermes mcp test imem
```

这会把 iMem 添加为 Agent Skill 和远程 MCP 集成，不会取代 Hermes 内置的 Memory
Provider。

### 2E. 安装 DeepSeek Harness Plugin

在 DeepSeek Harness Desktop 中：

1. 打开**插件**，选择**添加插件**，输入 `dsh-plugin-imem`。
2. 核对已安装包的版本，完全退出并重新启动 DSH。
3. 若插件有账号区域，选择**连接 iMem**，在浏览器中确认所需访问权限。
   OAuth 授权及刷新由 DSH 管理；连接不代表允许自动保存或召回。
4. 若没有账号区域（旧版 DSH），使用 Personal API Key 回退：在 Windows 的
   `%USERPROFILE%\.dsh\.env` 或 macOS/Linux 的 `~/.dsh/.env` 中配置
   `IMEM_API_KEY=your-api-key`，也可在 DSH credential store 的 refs 下添加
   该 Key 并保留其他配置。重启 DSH 后新建会话。

CLI / Web profile：

```bash
dsh plugin --profile web add dsh-plugin-imem
dsh web
```

根据宿主能力使用账号区域或 API Key 回退。连接器仅注册一个名为 `imem` 的
认证 Streamable HTTP MCP 服务，同时安装 canonical Skill，不要重复注册。
请妥善保管凭据。有关 0.2.1 候选版、兼容方式及发布验证门槛，见
[DSH 包说明](plugins/imem-dsh/)；不要假设 npm latest 已含本次审核的 P0 Skill。

### 仅连接 MCP

如果只需要工具、不需要 Plugin 附带的 Skill，可以直接连接 MCP：

```bash
codex mcp add imem --url https://imem.xin/mcp --bearer-token-env-var IMEM_API_KEY
```

不要同时使用 Direct MCP 和 Plugin；两者都会注册名为 `imem` 的 MCP Server。
Direct MCP 同样遵循意图边界，可通过 tools/list 或 `imem_health` 只读验证，
无需写入真实记录。

## 使用示例

| 请求 | 预期目的地或操作 |
|---|---|
| 记一下我电脑上的命令需要这样调用。 | 宿主或项目指令，不调用 iMem |
| 把电脑命令收藏到 iMem，换设备时查看。 | iMem 笔记 |
| 把这个菜谱存到约定的个人知识库。 | iMem 为约定目的地时创建笔记 |
| 我们今天做了这个决策。 | 不写入 |
| 查找我已保存的 iMem 决策。 | 仅相关读取 |
| 在 iMem 中安排周五 10:00 的设计评审。 | 创建日程，没要求提醒则不附加 |
| 在 iMem 设计评审开始前一天提醒我。 | 为选定日程添加提醒 |
| 生成报告 / 保存到本地项目。 | 不上传 iMem |
| 把报告保存到 iMem。 | 私有 Artifact |
| 加入其他指定日历。 | 尊重指定目的地 |

可使用 `$imem-skill` 显式调用；Claude Code 中的命名空间形式为
`/imem:imem-skill`。目的地和用户操作意图清楚时，无需每次指定品牌名。

## 环境要求

推荐的远程模式只需要：

- iMem 账号与 Personal API Key（DSH 托管 OAuth 路径无需 API Key）
- 支持 Streamable HTTP MCP 和本地 Skill 的 Agent 宿主
- 可以访问 `https://imem.xin/mcp`

不需要运行本地 Python 进程或 stdio MCP 适配器。

## Agent 平台支持

| 平台 | 状态 |
|---|---|
| Codex | 已支持 GitHub Marketplace Plugin |
| Claude Code | 已完成 GitHub Marketplace Plugin 打包；待实机安装验证 |
| WorkBuddy / CodeBuddy | 已完成兼容的 GitHub Marketplace Plugin 打包；待实机安装验证 |
| Hermes Agent | 已提供 Skill 直装与远程 MCP 安装说明；待实机安装验证 |
| DeepSeek Harness | 托管连接器候选包已打包、隔离合成及本地包安装验证；Desktop 账号/浏览器验证待完成 |
| 其他 Streamable HTTP MCP 宿主 | 协议兼容，尚未验证 |
| OpenCode、Cursor | 计划验证 |

“计划支持”或“协议兼容”不代表当前已经完成安装验证。

## 兼容性

```text
Skill 版本：v0.3.1
DeepSeek Harness 候选包版本：v0.2.1
Skill 名称：imem-skill
生产 MCP：https://imem.xin/mcp
支持的 MCP 兼容基线：2026-11-02
普通 Plugin 兼容基线：Personal API Key Bearer Token
DSH 连接器：宿主支持时使用 OAuth，否则为 API Key 回退
```

已部署服务可能公布更新的合同版本。服务端必须提供
[MCP 工具规范](skills/imem-skill/references/mcp-tool-spec.md) 中描述的行为。
版本化的机器可读工具契约位于
[`contracts/remote-mcp.json`](contracts/remote-mcp.json)。

## 安全与数据边界

正常调用路径：

```text
Agent -> 远程 MCP -> 已部署的 iMem 服务
```

Skill 不得直接读写 SQLite、JSONL 用户数据、服务器数据目录或服务实现模块。

## 正式打包源

本仓库是唯一正式打包源。唯一可编辑的 Skill 位于 skills/imem-skill/；
plugins/imem/skills/imem-skill/ 和 plugins/imem-dsh/skills/imem-skill/
是生成的镜像。包根目录为 plugins/imem/ 和 plugins/imem-dsh/。
名为 red-skill 的历史目录或归档包均属于已排除的旧副本，
Marketplace manifest、同步脚本、CI workflow 和发布任务都不得选择它们。

机器可读的边界声明位于 contracts/package-sources.json。CI 会验证该声明、
Skill 镜像内容、所有打包入口，以及仓库中不存在预构建 ZIP 归档。

## 验证

以下检查不需要任何密钥：

`skills/imem-skill/` 是唯一需要编辑的 Skill 源。修改后运行
`python tools/sync_plugin_skill.py`，同步 Plugin 中的打包副本。

```bash
python test/check_publication_layout.py
python test/check_standalone_repository.py
python test/check_package_boundary.py
python test/check_remote_mcp_contract.py
python test/check_plugin_package.py
python test/check_deepseek_harness_package.py
node test/check_deepseek_harness_runtime.mjs
python test/check_intent_routing.py
python tools/sync_plugin_skill.py --check

cd plugins/imem-dsh
npm pack --dry-run
```

## 升级

Codex：

```bash
codex plugin marketplace upgrade imem-plugins
```

Claude Code：

```text
/plugin marketplace update imem-plugins
/reload-plugins
```

WorkBuddy / CodeBuddy：

```text
/plugin marketplace update imem-plugins
/reload-plugins
```

Hermes：

```bash
hermes skills check
hermes skills update
hermes mcp test imem
```

DeepSeek Harness：

Desktop 用户可在**插件**页面更新已安装的包。Web profile 用户运行：

```bash
dsh plugin --profile web update dsh-plugin-imem
```

升级后新建任务或会话。核对实际加载的 Skill 描述和路由规则（包含目的地判断）
及安装包版本；旧独立 Skill 或缓存的插件/MCP 元数据可能仍然生效。通过宿主支持
的刷新或重新加载路径处理，用 tools/list 或 `imem_health` 只读验证，不写真实
笔记。宿主行为验证不同于静态包检查，见 [mock 验收矩阵](test/intent-routing-acceptance.md)。

## 卸载

```bash
codex plugin remove imem@imem-plugins
codex plugin marketplace remove imem-plugins
```

Claude Code：

```text
/plugin uninstall imem@imem-plugins
/plugin marketplace remove imem-plugins
```

WorkBuddy / CodeBuddy：

```text
/plugin uninstall imem@imem-plugins
/plugin marketplace remove imem-plugins
```

Hermes：

```bash
hermes skills uninstall imem-skill
hermes mcp remove imem
```

DeepSeek Harness：

Desktop 用户可在**插件**页面移除已安装的包。Web profile 用户运行：

```bash
dsh plugin --profile web remove dsh-plugin-imem
```

如果希望以后重新安装，可以保留 iMem Marketplace。不再使用该集成时，在 Web App 中
撤销对应的 API Key。

## 项目状态

- 项目仍处于实验阶段。
- 本仓库不部署 iMem 服务，也不签发 API Key。
- 普通 Plugin/Skill 的兼容基线仍为用户自行创建的 Personal API Key。DSH 候选包保留已发布连接器的 OAuth 及 API Key 回退；npm 正式发布及真实 Desktop OAuth 验证仍待完成。
- 提醒发送渠道取决于已部署服务。
- Codex 是当前经过线上实机验证的 Agent 路径。
- Claude Code 已完成安装包和静态契约实现；仍需在安装了 Claude Code 的环境中实机验证。
- WorkBuddy / CodeBuddy Marketplace 入口和 Hermes 安装路径已实现；仍待实机安装验证。
- DeepSeek Harness 原生 bundle 已完成打包和静态校验；连接器候选版包含隔离合成测试，真实 Desktop OAuth 流程仍待独立验证。

## 安全

安全问题请按照[安全策略](SECURITY.md)报告。请勿在公开 Issue 中包含 API Key、
访问令牌或私人用户数据。

## 许可证

本项目基于 [MIT License](LICENSE) 发布。

<div align="center">

为自主选择保留信息的用户而构建。

</div>
