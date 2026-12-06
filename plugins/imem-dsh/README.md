# iMem for DeepSeek Harness

This bundle installs the canonical iMem Agent Skill and connects DeepSeek
Harness to the authenticated remote MCP service at `https://imem.xin/mcp`.
Manage your own personal knowledge, schedules, reminders and private deliverables in iMem. Save information you choose to keep in iMem. Connecting does not enable automatic saving or recall, and iMem is not the host's internal memory.

## Requirements

- DeepSeek Harness `>=0.2.1-rc.1 <0.3.0`
- An iMem account
- Network access to `https://imem.xin/mcp`

This package contains the managed DSH connector and the canonical Skill. The
connector selects authentication based on the installed host's capability,
preserving published 0.2.0 behavior:

- When DSH exposes `mcpManager.startAuthorization` (the 0.2.0 documentation
  describes DSH `>=0.2.3-alpha.1`), use the DSH-managed OAuth account
  connection. DSH handles Authorization Code with PKCE, grants and refresh.
- Otherwise, use the Personal API Key fallback through the DSH credential
  named `IMEM_API_KEY` (including the older DSH 0.2.1/0.2.2 path).

No credentials or install script are shipped. OAuth and API-key modes both
expose the same authenticated iMem MCP tools. The shared Skill's
2026-11-02 compatibility baseline describes the API-key path used by the
ordinary Plugin; DSH handles OAuth in the host, not in Skill instructions.
Connecting or granting scopes is permission to access tools, not consent to
automatically save or recall information.

## Install

### DeepSeek Harness Desktop

1. Open **Plugins** and choose **Add plugin**.
2. Enter `dsh-plugin-imem` and choose **Install**.
3. Fully quit and reopen DeepSeek Harness; a newly installed or updated bundle
   joins the Desktop Profile on its next start.
4. Make sure the installed iMem plugin is enabled.
5. If the plugin has an account section, choose **Connect iMem**, then approve
   access in the browser. Otherwise configure the API-key fallback below.
6. Fully restart DSH after adding a fallback credential, then start a new session.

The package name works with the npm registry after the intended version has
been published. Verify the installed version rather than assuming the latest
package contains the new P0 Skill. During isolated local development, the
dialog also accepts the absolute path to this `plugins/imem-dsh` directory.

### Personal API Key fallback

On DSH without the OAuth account section, create a Personal API Key at
<https://imem.xin/app/api-keys> and configure `IMEM_API_KEY` in the DSH credential
store at `~/.dsh/.credentials.yaml`:

```yaml
version: 1
refs:
  IMEM_API_KEY: your-personal-api-key
records: {}
```

If that file already exists, preserve its other refs and records; only add
the key under refs. Alternatively use `IMEM_API_KEY=your-personal-api-key` in
`~/.dsh/.env` (Windows: `%USERPROFILE%\.dsh\.env`), then restart DSH.
Keep the credential private and never commit it, share it or put it in prompts.

### CLI / Web profile

```bash
dsh plugin --profile web add dsh-plugin-imem
dsh web
```

Open **Plugins**, select iMem, and use **Connect iMem** when an account section
is present. Otherwise configure `IMEM_API_KEY` before starting `dsh web`.
The connector automatically selects one supported mode, not both; do not
register a second MCP entry named `imem`.

## What the bundle adds

- The canonical `imem-skill` instructions and references
- One authenticated Streamable HTTP MCP server named `imem`, using DSH-managed OAuth or legacy API-key fallback
- User-requested personal knowledge, private Artifact, schedule, and reminder workflows backed by iMem

## Verify

Start a new Session, verify the active Skill version and inspect the MCP tools
(names beginning with `mcp__imem__`). Ask it to check iMem availability using
`imem_health` only; no real notes or reminders need to be created. Check for
older standalone Skill copies or cached metadata if the description is stale.

Do not install a second MCP entry named `imem`; DeepSeek Harness rejects
duplicate server names in the same scope.

## Upgrade and uninstall

In Desktop, manage the installed package from the **Plugins** page, fully quit
and reopen DSH after an update, and verify the active Skill and version. For
the Web profile, use:

```bash
dsh plugin --profile web update dsh-plugin-imem
dsh plugin --profile web remove dsh-plugin-imem
```

Restart the Web profile after updating the bundle. For OAuth, the account
section in DSH manages sign-out; if you also intend to remove the saved grant,
sign out there before uninstalling. For API-key mode, remove the credential
from DSH separately and revoke the key in the iMem Web App when no longer
needed. Updating does not automatically remove existing credentials.

## Release compatibility (0.2.1 candidate)

The published 0.2.0 package's managed connector is traceable to repository
commit a225da1bbe8d42f88f14d57f3ed7391dddf87116 (PR #7). This candidate
retains its registration/credential paths and the reviewed P0 Skill and
product boundaries, without adding runtime dependencies or install scripts.
It requires independent review, packed-install and mock regression checks,
and one authorized isolated Desktop account/browser connection verification
before npm publication. Mock tests are not proof of live OAuth or host routing.

## Source and support

- Source: <https://github.com/hxliu4mcgill/iMem-skill/tree/main/plugins/imem-dsh>
- Issues: <https://github.com/hxliu4mcgill/iMem-skill/issues>
- iMem documentation: <https://docs.imem.xin/>

This package is an independent, unofficial integration and is not affiliated
with or endorsed by DeepSeek AI.
