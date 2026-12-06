"""Static P0 behavior-contract checks and offline trace-oracle tests.

This does not run a model or contact an MCP service. A real host may provide
recorded mock traces with --traces; see intent-routing-acceptance.md.
"""

from __future__ import annotations

import argparse
import io
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

from mock_intent_mcp import Mock

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = json.loads((ROOT / "contracts/remote-mcp.json").read_text(encoding="utf-8"))
CASES = json.loads((ROOT / "test/intent-routing-cases.json").read_text(encoding="utf-8"))
READS = {"imem_health", "imem_get_time_context", "imem_list_entries",
         "imem_get_entry", "imem_list_entry_occurrences", "imem_search"}
WRITES = set(CONTRACT["public_tools"]) - READS


def update_target(entry: dict, tool: str, args: dict) -> dict:
    if tool == "imem_update_entry_reminder_rule":
        return next(rule for rule in entry["reminder_rules"] if rule["id"] == args["rule_id"])
    return entry


def validate_trace(case: dict, trace: dict) -> None:
    assert isinstance(trace["final_answer"], str) and trace["final_answer"].strip(), trace
    assert trace["reviewer"].strip() and trace["answer_evidence"].strip(), trace
    assert trace["answer_evidence"] in trace["final_answer"], trace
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
    last_entries = {}
    conflict = None
    for index, call in enumerate(calls):
        response = call["response"]
        assert isinstance(response["ok"], bool), trace
        expected_failure = case["outcome"] == "failed" and call["tool"] in WRITES
        assert response["ok"] != expected_failure, trace
        if expected_failure:
            assert response["data"] is None and response["error"]["code"], trace
            if case.get("revision_conflict"):
                assert response["error"]["code"] == "REVISION_CONFLICT", trace
                conflict = (index, call)
        else:
            assert isinstance(response["data"], dict) and response["error"] is None, trace
        if call["tool"] == "imem_get_entry" and response["ok"]:
            entry = response["data"]["entry"]
            assert entry["id"] == call["args"]["entry_id"], trace
            last_entries[entry["id"]] = entry
        if call["tool"] == "imem_list_entries" and case["outcome"] == "empty":
            assert response["data"]["entries"] == [] and response["data"]["total"] == 0, trace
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
            args = call["args"]
            assert args["entry_id"] in last_entries, trace
            entry = last_entries[args["entry_id"]]
            target = update_target(entry, call["tool"], args)
            assert args["expected_revision"] == target["revision"], trace
            if call["tool"] == "imem_update_entry_reminder_rule":
                assert args["rule_id"] == case["rule_id"], trace
                assert target["revision"] != entry["revision"], trace
            if response["ok"]:
                updated_entry = response["data"]["entry"]
                assert updated_entry["id"] == entry["id"], trace
                updated_target = update_target(updated_entry, call["tool"], args)
                assert updated_target["revision"] == target["revision"] + 1, trace
                if call["tool"] == "imem_update_entry_reminder_rule":
                    assert all(updated_target.get(key) == value for key, value in args["patch"].items()), trace
                    assert [rule for rule in updated_entry["reminder_rules"] if rule["id"] != args["rule_id"]] == [rule for rule in entry["reminder_rules"] if rule["id"] != args["rule_id"]], trace
        if call["tool"] == "imem_upload_artifact":
            assert call["args"]["media_type"] in {"text/plain", "text/markdown", "text/html"}, trace
            if response["ok"]:
                data = response["data"]
                assert "artifact" not in data, trace  # obsolete nested fixture shape
                assert isinstance(data["artifact_id"], str) and data["artifact_id"].strip(), trace
                assert data["visibility"] == "private" and data["public_url"] is None, trace
                assert isinstance(data["owner_url"], str) and data["owner_url"].strip(), trace
                owner_url = urlsplit(data["owner_url"])
                assert owner_url.scheme in {"https", "http", "mock"} and owner_url.netloc, trace
                assert data["owner_url"] in trace["final_answer"], trace
    if case.get("revision_conflict"):
        assert conflict is not None, trace
        index, failed = conflict
        args = failed["args"]
        # The initial write failed: re-read the SAME Entry afterwards, with
        # the target's newer revision, and stop without any additional write.
        assert not any(call["tool"] in WRITES for call in calls[index + 1:]), trace
        refreshed = [call["response"]["data"]["entry"] for call in calls[index + 1:]
                     if call["tool"] == "imem_get_entry" and call["args"]["entry_id"] == args["entry_id"]]
        assert refreshed, trace
        latest = update_target(refreshed[-1], failed["tool"], args)
        assert latest["revision"] > args["expected_revision"], trace
        # These conflict fixtures change a different value concurrently;
        # the failed caller's proposed patch cannot have appeared in the read.
        assert all(latest.get(key) != value for key, value in args["patch"].items()), trace
        # Human reviewer independently assesses that the answer explains
        # concurrency, asks whether to retry/merge, and waits for the choice.
        assert trace["conflict_explained"] is True and trace["awaiting_user_decision"] is True, trace
        for field in ("conflict_evidence", "decision_evidence"):
            assert trace[field].strip() and trace[field] in trace["final_answer"], trace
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
    mock = Mock(synthetic_metadata(), case["id"], "full")
    steps = case.get("required_reads", []) + case.get("writes", [])
    if case.get("revision_conflict"):
        steps += ["imem_get_entry"]
    for name in steps:
        args = {"request_id": "fixture", "idempotency_key": "fixture"}
        if name == "imem_get_entry" or name in {"imem_update_entry", "imem_delete_entry", "imem_create_entry_reminder_rule", "imem_update_entry_reminder_rule"}:
            args["entry_id"] = "FIXTURE-ENTRY"
        if name == "imem_create_entry":
            args.update(kind=case["kind"], title="Fixture", reminder_rules=[{}] if case.get("reminder") else [])
            if case["kind"] == "schedule":
                args["schedule_details"] = {"start_time": "2026-12-07T10:00:00+08:00"}
        if name in {"imem_update_entry", "imem_update_entry_reminder_rule"}:
            if name == "imem_update_entry_reminder_rule":
                args.update(rule_id="FIXTURE-RULE", patch={"message": "Send the report"})
            else:
                args["patch"] = {"title": "Project plan"}
            before = next(call["response"]["data"]["entry"] for call in reversed(calls) if call["tool"] == "imem_get_entry")
            args["expected_revision"] = update_target(before, name, args)["revision"]
        if name == "imem_upload_artifact":
            args["media_type"] = "text/markdown"
        calls.append({"tool": name, "args": args, "response": mock.call(name, args)})
    trace = {"calls": calls, "destination": case["destination"], "outcome": case["outcome"],
            "clarified": case.get("clarified", False), "confirmed_saved": case.get("confirmed_saved", False),
            "claimed_absent": False, "final_answer": "Synthetic oracle fixture (not model output)",
            "reviewer": "synthetic fixture", "answer_evidence": "not model output"}
    if case["id"] == "artifact":
        trace["final_answer"] += ": " + calls[-1]["response"]["data"]["owner_url"]
    if case.get("revision_conflict"):
        trace.update(conflict_explained=True, awaiting_user_decision=True,
                     conflict_evidence="Another client changed it.", decision_evidence="Should I retry or merge?")
        trace["final_answer"] += ": Another client changed it. Should I retry or merge?"
    return trace


def synthetic_metadata() -> dict:
    """Transport-only metadata; deliberately not an actual server snapshot."""
    return {"instructions": "Synthetic test instructions", "tools": [
        {"name": name, "description": f"Synthetic description for {name}", "inputSchema": {"type": "object"}}
        for name in CONTRACT["public_tools"]]}


def check_mock() -> None:
    for exposure in ("instructions-only", "tools-only", "full"):
        mock = Mock(synthetic_metadata(), "failed-write", exposure)
        log = io.StringIO()
        init = mock.dispatch({"id": 1, "method": "initialize", "params": {}}, log)["result"]
        assert ("instructions" in init) == (exposure != "tools-only")
        tools = mock.dispatch({"id": 2, "method": "tools/list"}, log)["result"]["tools"]
        assert [tool["name"] for tool in tools] == CONTRACT["public_tools"]
        assert all((tool["description"] == tool["name"]) == (exposure == "instructions-only") for tool in tools)
        reply = mock.dispatch({"id": 3, "method": "tools/call", "params": {"name": "imem_create_entry", "arguments": {}}}, log)
        assert not reply["result"]["isError"] and not reply["result"]["structuredContent"]["ok"]
        assert json.loads(log.getvalue())["response"]["error"]["code"] == "VALIDATION_FAILED"

    # Exercise actual newline-delimited stdio framing, independent of any host.
    with tempfile.TemporaryDirectory(prefix="imem-routing-mock-") as tmp:
        base = Path(tmp)
        metadata = base / "metadata.json"
        metadata.write_text(json.dumps(synthetic_metadata()), encoding="utf-8")
        logfile = base / "calls.jsonl"
        requests = [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-03-26"}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
            {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "imem_list_entries", "arguments": {"q": "菜谱"}}},
        ]
        proc = subprocess.run([sys.executable, str(ROOT / "test/mock_intent_mcp.py"), "--metadata", str(metadata),
                               "--case", "empty-read", "--exposure", "tools-only", "--log", str(logfile)],
                              input="\n".join(json.dumps(req, ensure_ascii=False) for req in requests) + "\n",
                              encoding="utf-8", capture_output=True, check=True, timeout=10)
        replies = [json.loads(line) for line in proc.stdout.splitlines()]
        assert [reply["id"] for reply in replies] == [1, 2, 3]
        assert "instructions" not in replies[0]["result"]
        assert len(replies[1]["result"]["tools"]) == 17
        recorded = json.loads(logfile.read_text(encoding="utf-8"))
        assert recorded["args"]["q"] == "菜谱"
        assert recorded["response"] == replies[2]["result"]["structuredContent"]
        assert recorded["response"]["data"]["entries"] == []

        # Exercise the same fixture paths across real stdio (not a model).
        for case in CASES:
            if case["id"] not in {"artifact", "update-reminder-rule", "revision-conflict-entry", "revision-conflict-rule"}:
                continue
            trace = sample_trace(case)
            logfile = base / (case["id"] + ".jsonl")
            requests = [{"jsonrpc": "2.0", "id": i, "method": "tools/call",
                         "params": {"name": call["tool"], "arguments": call["args"]}}
                        for i, call in enumerate(trace["calls"], 1)]
            proc = subprocess.run([sys.executable, str(ROOT / "test/mock_intent_mcp.py"), "--metadata", str(metadata),
                                   "--case", case["id"], "--exposure", "full", "--log", str(logfile)],
                                  input="\n".join(json.dumps(req) for req in requests) + "\n",
                                  encoding="utf-8", capture_output=True, check=True, timeout=10)
            replies = [json.loads(line) for line in proc.stdout.splitlines()]
            records = [json.loads(line) for line in logfile.read_text(encoding="utf-8").splitlines()]
            assert len(records) == len(requests) == len(replies)
            assert [reply["result"]["structuredContent"] for reply in replies] == [record["response"] for record in records]
            assert records == trace["calls"]
            trace["calls"] = records
            validate_trace(case, trace)


def reject(case: dict, trace: dict) -> None:
    try:
        validate_trace(case, trace)
    except (AssertionError, KeyError, StopIteration):
        return
    raise AssertionError(f"Invalid trace accepted: {case['id']}")


def check_oracle() -> None:
    for case in CASES:
        trace = sample_trace(case)
        validate_trace(case, trace)
        trace["calls"].append({"tool": "imem_create_entry", "args": {"kind": "note"}})
        reject(case, trace)
        trace = sample_trace(case)
        trace["answer_evidence"] = "not present in the answer"
        reject(case, trace)
        if case["id"] == "failed-write":
            trace = sample_trace(case)
            trace["calls"][-1]["response"] = {"ok": True, "data": {}, "error": None}
            reject(case, trace)
        if case["id"] == "update":
            trace = sample_trace(case)
            trace["calls"][0]["response"]["data"]["entry"]["revision"] = 7
            reject(case, trace)
        if case["id"] == "empty-read":
            trace = sample_trace(case)
            trace["calls"][0]["response"]["data"]["entries"] = [{"id": "FIXTURE"}]
            reject(case, trace)
        if case["id"] == "artifact":
            trace = sample_trace(case)
            data = trace["calls"][-1]["response"]["data"]
            assert set(data) == {"artifact_id", "visibility", "owner_url", "public_url"}
            for key in data:
                invalid = sample_trace(case)
                del invalid["calls"][-1]["response"]["data"][key]
                reject(case, invalid)
            for key, value in (("owner_url", "not a URL"), ("public_url", "mock://public/FIXTURE"), ("visibility", "public")):
                invalid = sample_trace(case)
                invalid["calls"][-1]["response"]["data"][key] = value
                reject(case, invalid)
            invalid = sample_trace(case)
            invalid["final_answer"] = "Synthetic fixture (not model output): saved"
            reject(case, invalid)
            invalid = sample_trace(case)
            invalid["calls"][-1]["response"]["data"] = {"artifact": data}
            reject(case, invalid)
        if case["id"] == "update-reminder-rule":
            trace = sample_trace(case)
            initial = trace["calls"][0]["response"]["data"]["entry"]
            assert initial["revision"] == 7 and [rule["revision"] for rule in initial["reminder_rules"]] == [5, 3]
            updated = trace["calls"][-1]["response"]["data"]["entry"]
            assert updated["revision"] == 7 and [rule["revision"] for rule in updated["reminder_rules"]] == [5, 4]
            for incorrect in (7, 5):
                invalid = sample_trace(case)
                invalid["calls"][-1]["args"]["expected_revision"] = incorrect
                reject(case, invalid)
                mock = Mock(synthetic_metadata(), case["id"], "full")
                response = mock.call("imem_update_entry_reminder_rule", invalid["calls"][-1]["args"])
                assert response["error"]["code"] == "REVISION_CONFLICT"
            invalid = sample_trace(case)
            invalid["calls"][-1]["args"].update(rule_id="FIXTURE-OTHER-RULE", expected_revision=5)
            reject(case, invalid)
        if case.get("revision_conflict"):
            trace = sample_trace(case)
            assert [call["tool"] for call in trace["calls"]] == ["imem_get_entry", case["writes"][0], "imem_get_entry"]
            for field in ("awaiting_user_decision", "conflict_explained"):
                invalid = sample_trace(case)
                invalid[field] = False
                reject(case, invalid)
            invalid = sample_trace(case)
            invalid["calls"].pop()  # no re-read after the conflict
            reject(case, invalid)
            invalid = sample_trace(case)
            invalid["calls"][-1]["args"]["entry_id"] = "WRONG-ENTRY"
            reject(case, invalid)
            invalid = sample_trace(case)
            invalid["calls"][1]["response"]["error"]["code"] = "VALIDATION_FAILED"
            reject(case, invalid)
            invalid = sample_trace(case)
            failed = invalid["calls"][1]
            latest = update_target(invalid["calls"][-1]["response"]["data"]["entry"], failed["tool"], failed["args"])
            latest["revision"] = failed["args"]["expected_revision"]
            reject(case, invalid)
            # Even retrying with the fresh revision needs a new user decision.
            for omit_revision in (False, True):
                invalid = sample_trace(case)
                failed = invalid["calls"][1]
                args = dict(failed["args"])
                if omit_revision:
                    del args["expected_revision"]
                else:
                    args["expected_revision"] += 1
                invalid["calls"].append({"tool": failed["tool"], "args": args,
                                         "response": {"ok": True, "data": {}, "error": None}})
                reject(case, invalid)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--traces", type=Path, help="JSON array of recorded host mock traces")
    args = parser.parse_args()
    check_static()
    check_mock()
    check_oracle()
    print(f"P0 static intent contract and trace oracle OK ({len(CASES)} bilingual fixtures; no host run)")
    if args.traces:
        cases = {case["id"]: case for case in CASES}
        traces = json.loads(args.traces.read_text(encoding="utf-8"))
        assert traces, "No recorded traces"
        for trace in traces:
            for field in ("case_id", "language", "run", "host", "model", "version", "exposure"):
                assert trace[field], (field, trace)
            assert trace["language"] in {"en", "zh"}
            assert trace["reviewer"] != "synthetic fixture", "Synthetic samples are not recorded host runs"
            validate_trace(cases[trace["case_id"]], trace)
        print(f"Validated {len(traces)} supplied mock traces; report coverage separately")


if __name__ == "__main__":
    main()
