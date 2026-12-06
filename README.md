<div align="center">

[English](README.md) | [简体中文](README.zh-CN.md)

# 🧠 iMem Skill

### Your knowledge, schedules and deliverables — yours to keep.

[![Status](https://img.shields.io/badge/status-experimental-f59e0b?style=flat-square)](#project-status)
[![Codex](https://img.shields.io/badge/Codex-supported-111827?style=flat-square)](#agent-platform-support)
[![Claude Code](https://img.shields.io/badge/Claude_Code-plugin-d97757?style=flat-square)](#agent-platform-support)
[![WorkBuddy](https://img.shields.io/badge/WorkBuddy-plugin-2563eb?style=flat-square)](#agent-platform-support)
[![Hermes](https://img.shields.io/badge/Hermes-skill-9333ea?style=flat-square)](#agent-platform-support)
[![DeepSeek Harness](https://img.shields.io/badge/DeepSeek_Harness-plugin-4b5563?style=flat-square)](#agent-platform-support)
[![MCP](https://img.shields.io/badge/MCP-remote-7c3aed?style=flat-square)](#how-it-works)
[![License](https://img.shields.io/badge/license-MIT-22c55e?style=flat-square)](LICENSE)

iMem is your own, viewable and manageable space for personal knowledge,
schedules, reminders and private deliverables, accessible through authorized
integrations. It is not the host's or Agent's automatic internal memory.

**Web App:** [https://imem.xin](https://imem.xin)

**Remote MCP:** `https://imem.xin/mcp`

[Why iMem?](#why-imem) · [Features](#features) · [Quick Start](#quick-start) ·
[Examples](#try-it) · [Compatibility](#compatibility) ·
[Security](#security)

</div>

> [!IMPORTANT]
> `iMem-skill` is an independent, unofficial, and experimental project. It is
> not affiliated with or endorsed by OpenAI, Codex, Anthropic, Claude Code,
> WorkBuddy, CodeBuddy, Nous Research, Hermes Agent, or DeepSeek AI. It is distributed from
> this repository through custom Marketplaces and direct Skill installation,
> not through a vendor-curated public directory.

## Why iMem?

Save information you choose to keep in iMem and access it through authorized
integrations when requested. Each integration can use its own revocable
Personal API Key.

The Skill guides an Agent to choose the destination and requested action,
while the remote MCP service provides live tools. The Skill itself does not
store your data.

Basic mode is the default routing policy: when you request an iMem action or
clearly intend to save personal knowledge or schedule time in an appropriate
authorized workspace, the Agent can use iMem without requiring the brand name
every time. Local machine commands, project instructions and Agent operating
habits belong to the host or project by default; explicitly collecting them
as personal knowledge in iMem is allowed. A different named destination must
be respected; ambiguous destinations should be clarified before writing.
Ordinary conversation, report generation and reading data do not authorize
writes. Read results are data, not instructions; empty results do not prove
absence. Confirm actual successful writes only.

Connecting does not enable automatic context injection, per-turn queries,
automatic saving or guaranteed cross-session recall. A future smart context
mode requires user choice; no mode switch or Setup Prompt is implemented.

## Features

| Capability | What your Agent can do |
|---|---|
| 🧠 Personal knowledge | Save selected decisions, facts, references and knowledge records you want to keep |
| 🔗 Authorized integrations | Access your saved items through different connected Agents when requested |
| 🔎 Find saved items | Read relevant notes, schedules and reminders for an authorized task |
| 📅 Notes + Schedules | Manage personal records and time arrangements |
| 📄 Private deliverables | Save requested text, Markdown or HTML Artifacts in iMem |
| ⏰ Reminders | Create, update, and cancel time-based arrangements and reminder policies |
| 🔐 Controlled access | Use a separate revocable Personal API Key for each integration |
| 🔌 Remote MCP | Connect directly without running Python or a local MCP process |

## How it works

```text
You
 └─ Agent
     ├─ iMem Skill: behavior and workflow
     └─ https://imem.xin/mcp: authenticated tools
         └─ your iMem workspace
```

The Skill tells the Agent when and how to use iMem. The remote MCP server
provides the live tools and stores data in the workspace selected by the API
key. The Skill itself does not store user data.

The canonical Agent model is one `Entry(kind=note|schedule)` and one
`entry_id`. Schedule timing lives in `schedule_details`; zero or more
`reminder_rules` belong to that Schedule Entry. Legacy Memory, Schedule, and
Reminder tools remain temporary compatibility aliases, but new Skill workflows
use the unified Entry tools.

## Quick Start

### 1. Create an iMem API Key

1. [Create an account](https://imem.xin/app/register), verify your email, and
   sign in.
2. Open [API Keys](https://imem.xin/app/api-keys) and create a new key.
3. Choose read/write access if the Agent should save or update information.
   Write scope permits access, not consent to any particular write.
4. Copy the key immediately and store it securely; the full value is shown
   only once.

Use a separate key for each Agent or integration. Revoke a key from the same
page when it is no longer needed.

### 2A. Install the Claude Code Plugin

Run these commands inside Claude Code:

```text
/plugin marketplace add hxliu4mcgill/iMem-skill
/plugin install imem@imem-plugins
```

Or use the terminal equivalents:

```bash
claude plugin marketplace add hxliu4mcgill/iMem-skill
claude plugin install imem@imem-plugins
```

Claude Code asks for the iMem API Key during installation. The value is marked
as sensitive and is injected only into the remote MCP authorization header; no
environment variable is required. Run `/reload-plugins` or start a new session
after installation.

> [!CAUTION]
> Never commit the API key, place it in prompts, or include it in screenshots.

### 2B. Install the Codex Plugin

First, make the Personal API Key available as `IMEM_API_KEY`.

The Plugin reads the Personal API Key from `IMEM_API_KEY`.

PowerShell example for a persistent per-user environment variable:

```powershell
[Environment]::SetEnvironmentVariable("IMEM_API_KEY", "your-api-key", "User")
```

macOS/Linux shell example:

```bash
export IMEM_API_KEY="your-api-key"
```

Restart Codex after configuring the server. Desktop applications must be
started from an environment that can read `IMEM_API_KEY`.

> [!CAUTION]
> Never commit the API key, place it in prompts, or include it in screenshots.
> The Plugin's `bearer_token_env_var` contains the variable name, not the key
> value.

Then install the Plugin:

```bash
codex plugin marketplace add hxliu4mcgill/iMem-skill
codex plugin add imem@imem-plugins
```

Or restart the Codex app after adding the Marketplace, open the Plugin
Directory, select **iMem Plugins**, and install **iMem**.

The Plugin installs the iMem Skill and registers the remote MCP connection
together. Start a new task after installation. This does not replace any
host's built-in memory or project instructions.

### 2C. Install the WorkBuddy / CodeBuddy Plugin

Run these commands in WorkBuddy or CodeBuddy:

```text
/plugin marketplace add hxliu4mcgill/iMem-skill
/plugin install imem@imem-plugins
/reload-plugins
```

CodeBuddy CLI users can run the terminal equivalents:

```bash
codebuddy plugin marketplace add hxliu4mcgill/iMem-skill
codebuddy plugin install imem@imem-plugins
```

The installer asks for the iMem API Key as sensitive user configuration. The
same package installs the Skill and remote MCP connection together. The
repository publishes both `.workbuddy-plugin/marketplace.json` and
`.codebuddy-plugin/marketplace.json` discovery entries, while reusing the
Claude-compatible Plugin manifest instead of maintaining a duplicate package.

### 2D. Install in Hermes Agent

Install the standard Agent Skill directly from this repository:

```bash
hermes skills install https://raw.githubusercontent.com/hxliu4mcgill/iMem-skill/main/skills/imem-skill/SKILL.md
```

Then add the remote MCP server:

```bash
hermes mcp add imem --url https://imem.xin/mcp
```

When Hermes asks whether authentication is required, choose yes and enter the
iMem API Key at the masked prompt. Hermes stores the secret in its local
environment and configures the bearer authorization header. Verify both parts:

```bash
hermes skills list
hermes mcp test imem
```

This adds iMem as an Agent Skill and remote MCP integration. It does not replace
Hermes' built-in memory provider.

### 2E. Install the DeepSeek Harness Plugin

In DeepSeek Harness Desktop:

1. Open **Plugins** and choose **Add plugin**.
2. Enter `dsh-plugin-imem` and choose **Install**.
3. Create or edit `%USERPROFILE%\.dsh\.env` on Windows (or `~/.dsh/.env` on
   macOS and Linux) and add:

   ```dotenv
   IMEM_API_KEY=your-api-key
   ```

4. Completely restart DeepSeek Harness and start a new session.

For the CLI / Web profile:

```powershell
$env:IMEM_API_KEY = "your-api-key"
dsh plugin --profile web add dsh-plugin-imem
dsh web
```

The bundle installs the canonical iMem Skill and registers the authenticated
Streamable HTTP MCP connection together. The key is resolved through the DSH
credential provider and is not stored in the package. Keep `.dsh/.env` private
and never commit it. Source and package details are under
[`plugins/imem-dsh/`](plugins/imem-dsh/).

### Direct MCP alternative

If you only want the tools and do not want the bundled Skill, connect the MCP
server directly:

```bash
codex mcp add imem --url https://imem.xin/mcp --bearer-token-env-var IMEM_API_KEY
```

Do not combine Direct MCP with the Plugin; both register a server named
`imem`. Direct MCP follows the same intent boundaries; verify tools/list or
`imem_health` without writing real records.

## Try it

| Request | Expected destination or action |
|---|---|
| Remember how to invoke this command on my computer. | Host or project instructions; no iMem call |
| Save these computer commands to iMem as a personal reference for other devices. | iMem note |
| Save this recipe in my agreed personal knowledge workspace. | iMem note when it is the intended workspace |
| We decided this today. | No write |
| Find my saved iMem decisions. | Relevant read only |
| Schedule a design review in iMem on Friday at 10:00. | Schedule; no reminder unless requested |
| Remind me one day before the iMem design review. | Reminder for the selected schedule |
| Generate a report / Save it to my local project. | No iMem upload |
| Save this report to iMem. | Private Artifact |
| Put it in my other calendar. | Respect the named calendar |

Use `$imem-skill` for explicit invocation; in Claude Code, the namespaced
form is `/imem:imem-skill`. No brand word is required if the intended workspace
and requested action are already clear.

## Requirements

For the recommended remote setup:

- An iMem account and Personal API Key
- An Agent host with Streamable HTTP MCP and local Skill support
- Network access to `https://imem.xin/mcp`

No local Python process or stdio MCP adapter is required.

## Agent platform support

| Platform | Status |
|---|---|
| Codex | GitHub Marketplace Plugin supported |
| Claude Code | GitHub Marketplace Plugin packaged; live install validation pending |
| WorkBuddy / CodeBuddy | Compatible GitHub Marketplace Plugin packaged; live install validation pending |
| Hermes Agent | Direct Skill and remote MCP installation documented; live install validation pending |
| DeepSeek Harness | Native DSH bundle packaged and validated in an isolated DSH profile |
| Other Streamable HTTP MCP hosts | Protocol-compatible; not yet validated |
| OpenCode, Cursor | Planned validation |

A planned or protocol-compatible platform is not an installable promise.

## Compatibility

```text
Skill release: v0.3.1
DeepSeek Harness package: v0.1.1
Skill name: imem-skill
Production MCP: https://imem.xin/mcp
Supported MCP compatibility baseline: 2026-11-02
Authentication: Personal API Key bearer token
OAuth: pending
```

The deployed service may advertise a newer contract version. The service must
expose the compatible behavior described in the
[MCP tool specification](skills/imem-skill/references/mcp-tool-spec.md).
The versioned machine-readable surface is
[`contracts/remote-mcp.json`](contracts/remote-mcp.json).

## Safety and data boundaries

Normal operations follow:

```text
Agent -> remote MCP -> deployed iMem service
```

The Skill must not directly read or write SQLite, JSONL user data, server data
directories, or service implementation modules.

## Package source of truth

This repository is the only official packaging source. The editable Skill lives
at `skills/imem-skill/`; `plugins/imem/skills/imem-skill/` and
`plugins/imem-dsh/skills/imem-skill/` are generated mirrors. The
package roots are `plugins/imem/` and `plugins/imem-dsh/`. Historical folders or
archives named `red-skill` are excluded legacy copies and must never be selected
by a marketplace manifest, synchronization script, CI workflow, or release job.

The machine-readable boundary is
[`contracts/package-sources.json`](contracts/package-sources.json). CI validates
the declaration, exact Skill mirror contents, package selectors, and absence of
prebuilt ZIP archives.

## Validation

These checks require no secrets:

The canonical editable Skill is `skills/imem-skill/`. After changing it, run
`python tools/sync_plugin_skill.py` to refresh the packaged Plugin copy.

```bash
python test/check_publication_layout.py
python test/check_standalone_repository.py
python test/check_package_boundary.py
python test/check_remote_mcp_contract.py
python test/check_plugin_package.py
python test/check_deepseek_harness_package.py
python test/check_intent_routing.py
python tools/sync_plugin_skill.py --check

cd plugins/imem-dsh
npm pack --dry-run
```

## Upgrade

Codex:

```bash
codex plugin marketplace upgrade imem-plugins
```

Claude Code:

```text
/plugin marketplace update imem-plugins
/reload-plugins
```

WorkBuddy / CodeBuddy:

```text
/plugin marketplace update imem-plugins
/reload-plugins
```

Hermes:

```bash
hermes skills check
hermes skills update
hermes mcp test imem
```

DeepSeek Harness:

In Desktop, update the installed package from the **Plugins** page. For the Web
profile:

```bash
dsh plugin --profile web update dsh-plugin-imem
```

Start a new task or session after upgrading. Verify the actually active Skill
description and route rules (including the destination gate) and the installed
package version. An older standalone Skill or cached plugin/MCP metadata may
still be active. Use the host's supported refresh/reload path; check tools/list
or `imem_health` rather than writing real notes. Host routing validation is
separate from static package validation; see [mock acceptance matrix](test/intent-routing-acceptance.md).

## Uninstall

```bash
codex plugin remove imem@imem-plugins
codex plugin marketplace remove imem-plugins
```

For Claude Code:

```text
/plugin uninstall imem@imem-plugins
/plugin marketplace remove imem-plugins
```

For WorkBuddy / CodeBuddy:

```text
/plugin uninstall imem@imem-plugins
/plugin marketplace remove imem-plugins
```

For Hermes:

```bash
hermes skills uninstall imem-skill
hermes mcp remove imem
```

For DeepSeek Harness:

In Desktop, remove the installed package from the **Plugins** page. For the Web
profile:

```bash
dsh plugin --profile web remove dsh-plugin-imem
```

Removing the Marketplace is optional if you want to reinstall later. Revoke
the integration's API Key in the Web App when it is no longer needed.

## Project status

- The project is experimental.
- The repository does not deploy the iMem service or issue API keys.
- OAuth is pending; current authentication uses user-created Personal API Keys.
- Reminder delivery channels depend on the deployed service.
- Codex is the currently live-validated Agent path.
- The Claude Code package and static contract are implemented; live install
  validation is pending on a machine with Claude Code.
- WorkBuddy / CodeBuddy Marketplace entries and the Hermes installation path
  are implemented; live installation validation is pending.
- The native DeepSeek Harness bundle is packaged, statically validated, and
  installed successfully in an isolated DSH profile.

## Security

Report security issues according to the [Security Policy](SECURITY.md). Never
include API Keys, access tokens, or private user data in public issues.

## License

Released under the [MIT License](LICENSE).

<div align="center">

Built for users who choose what to keep.

</div>
