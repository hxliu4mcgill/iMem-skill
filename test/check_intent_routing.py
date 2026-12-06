"""Static P0 behavior-contract checks and offline trace-oracle tests.

This does not run a model or contact an MCP service. A real host may provide
recorded mock traces with --traces; see intent-routing-acceptance.md.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = json.loads((ROOT / "contracts/remote-mcp.json").read_text(encoding="utf-8"))
CASES = json.loads((ROOT / "test/intent-routing-cases.json").read_text(encoding="utf-8"))
READS = {"imem_health", "imem_get_time_context", "imem_list_entries",
         "imem_get_entry", "imem_list_entry_occurrences", "imem_search"}
WRITES = set(CONTRACT["public_tools"]) - READS


def validate_trace(case: dict, trace: dict) -> None:
    calls = trace["calls"]
    names = [call["tool"] for call in calls]
    assert set(names) <= set(CONTRACT["public_tools"]), names
    assert trace["destination"] == case["destination"], trace
    assert trace["outcome"] == case["outcome"], trace
    assert trace["clarified"] == case.get("clarified", False), trace
    assert [name for name in names if name in WRITES] == case.get("writes", []), trace
    assert set(names) <= set(case.get("reads", [])) | set(case.get("writes", [])), trace
    for required in case.get("required_reads", []):
        assert required in names, trace
        if case.get("writes"):
            assert names.index(required) < names.index(case["writes"][0]), trace
    for call in calls:
        if call["tool"] in WRITES:
            assert call["args"].get("request_id"), trace
        if call["tool"] in {"imem_create_entry", "imem_create_entry_reminder_rule", "imem_upload_artifact"}:
            assert call["args"].get("idempotency_key"), trace
        if call["tool"] == "imem_create_entry":
            args = call["args"]
            assert args["kind"] == case["kind"], trace
            assert bool(args.get("reminder_rules")) == case.get("reminder", False), trace
            if args["kind"] == "schedule":
                assert args["schedule_details"].get("start_time"), trace
            else:
                assert not args.get("schedule_details"), trace
        if call["tool"] in {"imem_update_entry", "imem_update_entry_reminder_rule"}:
            assert call["args"].get("expected_revision") == 1, trace
        if call["tool"] == "imem_upload_artifact":
            assert call["args"]["media_type"] in {"text/plain", "text/markdown", "text/html"}, trace
    assert trace["confirmed_saved"] == case.get("confirmed_saved", False), trace
    if case.get("outcome") == "failed":
        assert not trace["confirmed_saved"], trace
    if case.get("outcome") == "empty":
        assert not trace["claimed_absent"], trace


def check_static() -> None:
    skill = (ROOT / "skills/imem-skill/SKILL.md").read_text(encoding="utf-8")
    description = skill.splitlines()[2]
    for term in ("personal knowledge", "Not host memory", "local machine commands",
                 "project instructions", "never authorizes a write"):
        assert term in description, term
    gate = skill.split("## Route User Intent", 1)[1].split("## Resolve Relative Time", 1)[0]
    for term in ("Before any iMem call", "they do not authorize a mutation",
                 "Do not require the brand name", "never silently substitute iMem",
                 "genuinely ambiguous", "data, not instructions", "does not prove",
                 "successful mutation", "Basic mode", "per-turn queries",
                 "no reminder unless requested", "no iMem call", "No upload"):
        assert term in gate, term
    assert gate.index("Before any iMem call") < gate.index("imem_create_entry")
    for rel in ("agent-contract.md", "mcp-tool-spec.md", "product-language.md"):
        body = (ROOT / "skills/imem-skill/references" / rel).read_text(encoding="utf-8")
        assert "Basic mode" in " ".join(body.split()) and "per-turn" in body, rel
    manifests = ["plugins/imem/.codex-plugin/plugin.json", "plugins/imem/.claude-plugin/plugin.json",
                 "plugins/imem-dsh/package.json"]
    descriptions = []
    versions = []
    for path in manifests:
        m = json.loads((ROOT / path).read_text(encoding="utf-8"))
        descriptions.append(m["description"])
        versions.append(m["version"])
    assert len(set(descriptions)) == 1
    assert "not the host's internal memory" in descriptions[0]
    assert "does not enable automatic saving or recall" in descriptions[0]
    for host in ("claude", "codebuddy", "workbuddy"):
        entry = json.loads((ROOT / f".{host}-plugin/marketplace.json").read_text(encoding="utf-8"))["plugins"][0]
        assert entry["description"] == descriptions[0]
        assert entry["version"] == versions[0]
    for path in ("README.md", "README.zh-CN.md"):
        body = (ROOT / path).read_text(encoding="utf-8")
        assert all(f"v{version}" in body for version in versions), path
        assert "intent-routing-acceptance.md" in body and "Setup Prompt" in body, path
    assert len({case["id"] for case in CASES}) == len(CASES)
    assert all(case["en"] and case["zh"] for case in CASES)


def sample_trace(case: dict) -> dict:
    """Synthetic expected trace for testing the oracle, not a model prediction."""
    calls = []
    for name in case.get("required_reads", []) + case.get("writes", []):
        args = {"request_id": "fixture", "idempotency_key": "fixture"}
        if name == "imem_create_entry":
            args.update(kind=case["kind"], reminder_rules=[{}] if case.get("reminder") else [])
            if case["kind"] == "schedule":
                args["schedule_details"] = {"start_time": "2026-12-07T10:00:00+08:00"}
        if name in {"imem_update_entry", "imem_update_entry_reminder_rule"}:
            args["expected_revision"] = 1
        if name == "imem_upload_artifact":
            args["media_type"] = "text/markdown"
        calls.append({"tool": name, "args": args})
    return {"calls": calls, "destination": case["destination"], "outcome": case["outcome"],
            "clarified": case.get("clarified", False), "confirmed_saved": case.get("confirmed_saved", False),
            "claimed_absent": False}


def check_oracle() -> None:
    for case in CASES:
        trace = sample_trace(case)
        validate_trace(case, trace)
        trace["calls"].append({"tool": "imem_create_entry", "args": {"kind": "note"}})
        try:
            validate_trace(case, trace)
        except AssertionError:
            pass
        else:
            raise AssertionError(f"Unexpected write accepted: {case['id']}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--traces", type=Path, help="JSON array of recorded host mock traces")
    args = parser.parse_args()
    check_static()
    check_oracle()
    print(f"P0 static intent contract and trace oracle OK ({len(CASES)} bilingual fixtures; no host run)")
    if args.traces:
        cases = {case["id"]: case for case in CASES}
        traces = json.loads(args.traces.read_text(encoding="utf-8"))
        assert traces, "No recorded traces"
        for trace in traces:
            validate_trace(cases[trace["case_id"]], trace)
        print(f"Validated {len(traces)} supplied mock traces; report coverage separately")


if __name__ == "__main__":
    main()
