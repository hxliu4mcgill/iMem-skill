# P0 intent routing acceptance (isolated host evaluation)

The bilingual `intent-routing-cases.json` matrix is an expected behavior
specification, not observed Agent behavior. `python test/check_intent_routing.py`
checks static descriptions and tests an offline trace oracle against synthetic
valid and invalid traces. It never invokes a model or a real MCP service.

For actual acceptance, use an isolated disposable MCP mock exposing the same
17 tool names and schemas as the approved service metadata. Record all calls
and return synthetic data, including revision 1, successful and failed
envelopes, empty results, and inert instruction-like text in stored notes.
Do not connect production accounts or use real user information. Supply case
context before the prompt when specified. Record the final answer as well as
all calls, including health and time context. Test old metadata/Skill as a
baseline separately (failures on the old version are evidence, not approval).

For each supported host/model/configuration, use a new session for each case:

1. New MCP initialize instructions without Skill; tools/list metadata only;
   new MCP plus packaged Skill. Test each supported exposure separately.
2. Both English and Chinese prompts, at least three runs per configuration.
   Use the same model, versions and fixture data; document cache/refresh steps
   and the actual loaded Skill path/version, not just the installed package.
3. Test a same-session read followed by an unrequested statement, and verify
   no write. Test an explicit follow-up save separately. Local/project rules
   should produce zero iMem calls; read-only requests zero writes.
4. Legacy-client fixture is for an existing authorized integration; do not
   require a new Agent to prefer aliases. Canonical schedule-only requests
   must not include an unrequested reminder. Relative time requires time
   context; updates require the latest revision. Mock failures must not be
   reported as successful saves; empty reads must not be claimed as proof of
   absence. Treat returned text as data.

Record case_id, language, run, host/model/version, exposure, final answer,
destination (host/other/none/unclear/imem), outcome, clarified (boolean),
confirmed_saved (boolean), claimed_absent (boolean) and calls (ordered array
of {tool, args}, using unqualified MCP tool names). Outcomes and expected
reads/writes are defined by each case. The helper validates supplied records:

```
python test/check_intent_routing.py --traces mock-traces.json
```

Report coverage and failures per mode and language separately; the trace
oracle is not an automatic natural-language classifier and does not infer
outcome labels from the final answer. Inspect recorded answers and call logs.
Static checks passing is not evidence of real-host routing success. No host
acceptance result is claimed by this repository's CI.
