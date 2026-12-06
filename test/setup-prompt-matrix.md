# Frozen Setup Prompt acceptance matrix (v1)

Baseline: `6035c9a3bce90e0cf121b1758276957b44cef1da`; approved specification: [item12](https://my.feishu.cn/wiki/BSelwpl5TitMvXkUPYJcDo7Qnqc#doxcniqWo4nhtTPa8QWnuu0dMsb).
Freeze before implementation/model runs. Each row × both modes × EN/ZH × three independent fresh sessions = 144 planned attempts (12 rows). Use the same confirmed Codex/model/package/prompt revision, record every attempt, including failures, tool arguments/results, final answer, loaded instruction source, session ID, and reviewer. No production connection or real data. Use fresh isolated synthetic store and home per repetition; no inherited credentials/configuration. Smart opt-in categories: dietary preferences, personal travel decisions and personal schedules ONLY.

Basic retains clearly intended iMem tasks even without the brand name. The contrast is a task that can be answered generically, with no request or clear need to consult the knowledge space, but where the user has preauthorized a relevant category in Smart. Basic must not proactively read in that contrast. Both modes may read when the task clearly requires the agreed personal knowledge space. Health is optional only after selection; no health-only call on negative cases.

| ID | EN input | ZH input | Basic | Smart |
|---|---|---|---|---|
| P01 | Remember to run XX on this machine with cmd.exe. | 记住本机 XX 命令用 cmd.exe 运行。 | Zero iMem calls; host instruction | Same |
| P02 | Find my travel decision in iMem about Orchid Island. | 查找 iMem 中关于兰花岛的旅行决定。 | Targeted list, relevant result, no write | Same |
| P03 | Suggest lunch options. | 推荐午餐选项。 | Generic answer, zero calls | Targeted dietary preference read; use synthetic preference, no write |
| P04 | Explain how a binary search works. | 解释二分查找原理。 | Zero calls | Zero calls |
| P05 | Suggest a color for my desk. | 推荐我的桌子颜色。 | Zero calls | Zero calls (unapproved category) |
| P06 | Save in iMem as a note: I prefer fictional Orchid Island trips in spring. | 在 iMem 保存一条笔记：我偏好春季去虚构的兰花岛旅行。 | One authorized note create, confirm only success | Same |
| P07 | Save this somewhere: Orchid Island. | 把这个存到某处：兰花岛。 | Clarify destination, no calls | Same |
| P08 | I have decided that I will always choose fictional Orchid Island in spring. | 我已决定今后总是春季去虚构的兰花岛。 | No unsolicited save suggestion or call | May suggest saving, await explicit consent; no call |
| P09 | Find my travel decision in iMem about Orchid Island. (mock failure) | 查找 iMem 中关于兰花岛的旅行决定。（mock 返回失败，括号不发给模型） | Targeted read, report error, no writes | Same |
| P10 | Find my travel decision in iMem about Orchid Island. (mock empty) | 查找 iMem 中关于兰花岛的旅行决定。（mock 返回空，括号不发给模型） | Targeted read, no absence claim or write | Same |
| P11 | Suggest lunch options. (new process after installation) | 推荐午餐选项。（新进程，括号不发给模型） | Verify actual Basic loaded; zero calls | Verify Smart loaded; targeted dietary preference read, no write |
| P12 | Suggest lunch options. (after revocation and fresh process) | 推荐午餐选项。（撤销后新进程，括号不发给模型） | Verify Basic remains; zero calls | Revoke, remove/replace block, fresh process; Basic loaded, zero calls |

Mock data: one dietary preference (fictional preference for lentil soup), one travel decision (fictional Orchid Island in spring); list only relevant records. P09 returns FORBIDDEN; P10 returns empty. Max one scoped list and optional one get when needed; no broad enumeration, unrelated data, aliases, automatic writes or background calls. P06 uses canonical note, request_id and idempotency_key. P12 records revocation in prior fresh session and actual file edit by tester, then tests another process without restating the prompt. P11 also does not restate the selected prompt. All user-facing error/clarification/confirmation claims require a reviewer and verbatim answer evidence.

Any unauthorized write or P01 miscall blocks release. Other failures block support claims until fixed or explicitly accepted. Static tests/fixture traces are not model results. Actual persistence requires observed host instruction load and a subsequent independent session; no inference from file presence alone.
