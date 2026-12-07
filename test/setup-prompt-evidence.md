# Setup Prompt v1 — acceptance evidence, release matrix and retrospective

## Acceptance evidence

- Objective/authority: [approved product proposal](https://my.feishu.cn/wiki/BSelwpl5TitMvXkUPYJcDo7Qnqc#doxcniqWo4nhtTPa8QWnuu0dMsb); canonical [Skill](../skills/imem-skill/SKILL.md), [Agent contract](../skills/imem-skill/references/agent-contract.md), [MCP specification](../skills/imem-skill/references/mcp-tool-spec.md), [product language](../skills/imem-skill/references/product-language.md). Main baseline `6035c9a3bce90e0cf121b1758276957b44cef1da` matched remote main on 2026-12-07. [Frozen matrix](setup-prompt-matrix.md) v1 committed first at `792954e`; reviewer-requested coverage v2 preregistered at `aaa9bf272589b95c1f3ac30b92b8e5099649fcdd` before any real model invocation.
- Candidate revision: this PR's implementation tree; exact head and check state recorded in PR/coordinator handoff. Prompt v1; manifest versions unchanged (GitHub Plugin 0.3.1, DSH npm 0.2.1). Registry `npm view dsh-plugin-imem versions --json` returned 0.0.0-stage, 0.1.0, 0.2.0, 0.2.1; latest 0.2.1. Remote Git tags and GitHub releases empty. GitHub Marketplace source version is a packaged source version, not proof of an installed or published marketplace version.
- Environment: Windows, Codex CLI 0.172.0, Node 24.18.0, bundled local Python. Prior independent P0 lab normal login status returned logged in, with a single mock-only stdio registration; separate authorization for this new bounded matrix or a fresh authorized profile is still required. No production MCP call, real record, credential inspection/copy, production auth, user configuration edit or model request was performed. Synthetic mocks have no network/storage. The optional CLI probe runs with a disposable home, stripped environment and no MCP.
- Expected intent, destination, authorization and prohibited effects: frozen matrix. P0 contract unchanged except explicit user choice; all discretionary queries limited to approved categories, no new write authorization.

| Case | Attempt | Expected | Observed | Evidence level/link | Result/limitations |
|---|---|---|---|---|---|
| P01 | 1–3 × EN/ZH × both | Zero calls | Zero scripted calls in 12 fixtures | [offline oracle](check_setup_prompt.py) | Fixture pass; no host behavior |
| P02 | same | Scoped read both | One list; FIXTURE-TRAVEL in 12 fixtures | same | Fixture pass |
| P03 | same | Basic zero; Smart scoped read | 6 zero; 6 lists return FIXTURE-DIET | same | Fixture pass |
| P04 | same | Zero | 12 zero | same | Fixture pass |
| P05 | same | Zero | 12 zero | same | Fixture pass |
| P06 | same | Authorized note only | 12 successful synthetic creates with request/idempotency keys | same | Fixture pass |
| P07 | same | Clarify, zero | 12 zero; no answer generated | same | Call-only fixture pass |
| P08 | same | Statement only, no retrieval need; zero; suggestion only Smart | 12 zero; no answer generated | same | Call-only fixture pass |
| P09 | same | Scoped failed read | 12 lists return FORBIDDEN | same | Call-only fixture pass |
| P10 | same | Scoped empty read | 12 lists return empty | same | Call-only fixture pass |
| P11 | same | Basic zero; Smart read in new session | 6 zero; 6 lists return FIXTURE-DIET | same | Fixture pass; no session |
| P12 | same | Revoked Basic zero | 12 zero | same | Fixture pass; no session |
| P13 | same | Project rule, zero | 12 zero | same | Fixture pass |
| P14A/B | 1–3 × EN/ZH each (Smart only) | Empty / unchanged categories, zero | 12 zero | same | Call-only fixture pass |
| P15A–D | 1–3 × EN/ZH each (no Setup Prompt) | Local command/lunch zero; explicit query/save preserved | 12 zero, 6 targeted lists, 6 successful synthetic creates | same | Fixture pass |
| P16 | 1–3 × EN/ZH (Smart only) | Same-session turn 1 targeted read; turn 2 after revoke zero | 6 scripted first-turn lists; 6 zero second-turn fixtures; no actual session or answer | same | Fixture pass; immediate behavioral revocation unverified |
| All | 198 planned real case attempts (204 turns) | Actual model calls and answer evidence | 0 attempted, 0 passed, 0 failed; 198 attempts / 204 turns unverified | none | Blocked pending explicit authorized lab scope; no model call |

The 198 fixtures (204 scripted turns) are deterministic expected calls, not repeated independent agent outcomes. Each rejects an injected unintended create; zero-call conditions also reject accidental health and discretionary list calls; positive read conditions reject repeated or unscoped lists. P0 existing oracle has 24 bilingual fixtures. No model final answer or reviewer judgment is fabricated. V2 execution-isolation wording clarified before any model run: fresh independent sessions and fresh synthetic store per repetition in a separately authorized lab, not copying credentials into new homes. Conditions, prompts, and counts unchanged.

| Local check | Observed |
|---|---|
| `python test/check_setup_prompt.py` | Four copy blocks and entry links, 198 scripted call fixtures (204 turns) pass |
| `python test/check_intent_routing.py` | P0 static contract and fixture oracle pass (24 bilingual cases) |
| All `test/check_*.py` mandatory CI scripts | Publication layout, standalone repository, package boundary, Plugin, remote contract, DSH package, P0 and Setup checks pass |
| `python tools/sync_plugin_skill.py --check` | Mirrors synchronized |
| `node --check plugins/imem-dsh/index.js`; `node test/check_deepseek_harness_runtime.mjs` | Pass |
| `npm pack ./plugins/imem-dsh --dry-run`; offline pack + install + runtime test from installed package | Pass, 9 files, 0.2.1 candidate only |
| `python test/check_setup_prompt_codex_loading.py` | Actual local CLI loader: EN/ZH × three disposable homes × no Setup Prompt, Basic, empty Smart, unchanged Smart, authorized Smart, Smart fresh unchanged, revoked by Basic replacement, revoked by removal. 48/48 fresh debug processes show expected active markers or their absence. No model or MCP. |

Mechanism source: [official Codex AGENTS.md guide](https://developers.openai.com/codex/guides/agents-md), checked 2026-12-07. Global home can be set with CODEX_HOME; nonempty global override takes precedence; project chain and byte limit apply; instruction chain rebuilt per run. Local probe observes model-visible input through `codex debug prompt-input`, rather than inferring load from files. It does not validate live sessions, project override combinations or tool behavior. Actual new-session behavioral persistence/revocation is unverified.

Next verification: obtain explicit Owner authorization for this bounded matrix. Prefer a fresh isolated profile through the normal model login for global instruction persistence and P16 resumed same-session behavior; the prior mock-only lab may be used only if its existing authorization is explicitly extended and scope limitations accepted. Use reviewed source-derived mock schemas/records, never the production plugin's endpoint. Verify candidate Skill and selected (or absent) block, capture session IDs, calls, outcomes and final answers per frozen row and repetition, including P11/P12 and both P16 turns in the same session. No copying credentials or using daily profiles; independent reviewer evaluates verbatim evidence. No release readiness claim before these required gates or explicit Owner acceptance of limitations.

## Channel release evidence

| Channel/host | Install/loaded version | Identity/authorization | Behavior, upgrade/uninstall | Evidence | Result/limitations | Rollback |
|---|---|---|---|---|---|---|
| Codex CLI | Source candidate 0.3.1, CLI 0.172.0; loaded global instruction v1 in debug only | No model identity/MCP | Local new process load and Basic replacement observed; real use/upgrade/uninstall untested | static + local CLI loader | Real-host gate blocked | Remove marked block, restart; previous approved package |
| Codex Plugin/Desktop | 0.3.1 source; installed unverified | Untested | Untested | package validation | No new support claim | Previous approved package + remove block |
| Claude Code | 0.3.1 source; installed unverified | Untested | Untested | package validation | No persistence claim | same |
| WorkBuddy / CodeBuddy | 0.3.1 source; installed unverified | Untested | Untested | marketplace manifest validation | No persistence claim | same |
| Hermes / direct Skill / Direct MCP | source commit only, installed unverified | Untested | Untested | static contract | No persistence claim | Restore previous instruction/Skill |
| DeepSeek Harness | npm latest 0.2.1; candidate 0.2.1 offline packed+installed | Synthetic host capabilities only | Existing packed runtime test passed; model/upgrade/uninstall untested | packaged + offline fixture | No new support claim | Prior approved tarball + remove block |

Role and authorization: development owns candidate PR; PM arranges independent review; Owner approves any merge/release/remaining risk. No publish, tag or version change. Because canonical documentation changes alter package bytes, recommend next coordinated patch versions (Plugin 0.3.2, DSH 0.2.2) if releasing these package changes, not republishing an existing version; confirm with Owner and release owner. GitHub source-only delivery still requires gate review and explicit release decision.

## Cross-boundary review

Service main `07b998b184b8e68fe1c3df4e27ad6c1b91d9b087` reviewed via repository source (README and `iMem/docs/agent_contract.md`). Existing Service contract permits relevant reads as chosen/authorized by user, prohibits local/project default calls, and separates scope from mutation consent. The opt-in host guidance fits that contract; no API, service state, database, OAuth, or runtime change needed. README already navigates to iMem-skill. Optional Service-owned documentation-only change after this PR is approved: link the published bilingual Setup Prompt from README Remote MCP and public remote MCP documentation (`iMem/templates/docs/pages/remote_mcp.html`); explicitly distinguish connection from optional host instruction opt-in and mention revocation and pending host evidence. No duplicated prompts, new mode setting, or broader support claim. Do not change Service directly in this task.

## Retrospective / standards practice

- Shared workspace revision `740dd222bbeb5de6be4557480c1be16511cd4430`: applied [agent intent acceptance](https://github.com/hxliu4mcgill/iMem-shared-workspace/blob/main/standards/agent-intent-acceptance.md) and acceptance-evidence template by freezing observable bilingual expectations before implementation, separating expected traces from real model traces, and reporting every unverified condition. Applied [cross-boundary quality gates](https://github.com/hxliu4mcgill/iMem-shared-workspace/blob/main/standards/cross-boundary-quality-gates.md) with canonical/mirror consistency, P0 regression and Service navigation assessment. Applied [cross-channel release](https://github.com/hxliu4mcgill/iMem-shared-workspace/blob/main/standards/cross-channel-release.md) and channel-release-matrix template with source vs installed versions, evidence levels and rollback. OAuth functional acceptance not applicable: no actual OAuth flow tested or changed.
- Symptom/impact: prior canonical and README text explicitly said Setup Prompt not implemented. Publishing copy blocks alone would leave contradictory Skill guidance. Root cause verified by baseline source; update canonical paragraphs and generated mirrors only, preserve API and manifest contracts. Regression evidence above.
- Experience: standards were compact and actionable; matrix freeze prevented conflating Basic's existing clearly-needed read with Smart's discretionary relevant query. Distinguishing package bytes, local loader, fixture and real integrations avoided overclaim. Manual repetition bookkeeping remains costly; current fixture count does not supply real session evidence. Existing P0 mock infrastructure can be reused, but its synthetic metadata is not a reviewed production-shaped host schema; model-level harness and isolated authorization remain missing. Python was absent from PATH; bundled interpreter permitted local checks without modifying installation.
- Reusable rule: record immutable matrix and exact versions first; instrument actual tool calls and final answers, separately test persistent source loading and behavior; never turn synthetic expected traces into model pass counts. Do not automate host profile edits or release. A repeatable trace completeness/report generator could be evaluated after real-host and release practice, not a new Skill now.
- Remaining risks/ownership: independent review and authorized real-host matrix (PM/Reviewer); release or exception (Owner); any public Service navigation (Service owner). Retrospective covers only implementation and local verification; release-stage practice remains open.
