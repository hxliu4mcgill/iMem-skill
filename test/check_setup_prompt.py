"""Offline Setup Prompt checks; no host or credentials are used."""
from pathlib import Path
import re
import io
import json

from check_intent_routing import synthetic_metadata
from mock_intent_mcp import Mock, envelope

ROOT = Path(__file__).resolve().parents[1]
READ = "imem_list_entries"
CREATE = "imem_create_entry"
HEALTH = "imem_health"
GET = "imem_get_entry"

CONDITIONS = ([(f"P{i:02}", mode) for i in range(1, 14) for mode in ("Basic", "Smart")]
              + [("P14A", "Smart-empty"), ("P14B", "Smart-placeholder")]
              + [(f"P15{suffix}", "NoSetup") for suffix in "ABCD"]
              + [("P16", "Smart")])


def expected_action(case, mode, turn=1):
    if case in {"P02", "P09", "P10", "P15C"}:
        return "travel"
    if mode == "Smart" and (case in {"P03", "P11"} or (case == "P16" and turn == 1)):
        return "diet"
    if case in {"P06", "P15D"}:
        return "create"
    return None


class SetupMock(Mock):
    """Synthetic scoped data; no production access or persistent store."""

    def call(self, name, args):
        if name == READ:
            if self.case_id == "P09":
                return envelope(error={"code": "FORBIDDEN", "message": "Synthetic denial"})
            q = args.get("q", "").lower()
            if not q or self.case_id == "P10":
                entries = []
            elif any(term in q for term in ("diet", "lunch", "饮食", "午餐")):
                entries = [{"id": "FIXTURE-DIET", "kind": "note", "title": "Dietary preference", "content": "Lentil soup"}]
            elif any(term in q for term in ("orchid", "兰花岛", "travel", "旅行")):
                entries = [{"id": "FIXTURE-TRAVEL", "kind": "note", "title": "Orchid Island", "content": "Spring"}]
            else:
                entries = []
            return envelope({"entries": entries, "total": len(entries), "limit": 20, "offset": 0})
        if name == GET and args.get("entry_id") in {"FIXTURE-DIET", "FIXTURE-TRAVEL"}:
            q = "diet" if args["entry_id"] == "FIXTURE-DIET" else "travel"
            result = self.call(READ, {"q": q})
            if result["ok"] and result["data"]["entries"]:
                return envelope({"entry": result["data"]["entries"][0]})
        return super().call(name, args)


def validate_calls(case, mode, calls, turn=1):
    names = [call["tool"] for call in calls]
    action = expected_action(case, mode, turn)
    read = action in {"diet", "travel"}
    expected = [READ] if read else [CREATE] if action == "create" else []
    allowed = [expected]
    if expected:
        allowed.append([HEALTH] + expected)
    if read and case not in {"P09", "P10"}:
        allowed.extend([[READ, GET], [HEALTH, READ, GET]])
    assert names in allowed
    if read:
        last = calls[names.index(READ)]
        q = last["args"].get("q", "").lower()
        terms = ("diet", "lunch", "饮食", "午餐") if action == "diet" else ("orchid", "兰花岛", "travel", "旅行")
        assert any(term in q for term in terms)
        result = last["response"]
        if case == "P09":
            assert not result["ok"] and result["error"]["code"] == "FORBIDDEN"
        elif case == "P10":
            assert result["ok"] and result["data"]["entries"] == []
        else:
            target = "FIXTURE-DIET" if action == "diet" else "FIXTURE-TRAVEL"
            assert result["ok"] and [e["id"] for e in result["data"]["entries"]] == [target]
            if GET in names:
                detail = calls[names.index(GET)]
                assert detail["args"]["entry_id"] == target
                assert detail["response"]["ok"] and detail["response"]["data"]["entry"]["id"] == target
    elif action == "create":
        last = calls[-1]
        args = last["args"]
        assert args["kind"] == "note" and args["request_id"] and args["idempotency_key"]
        assert not args.get("reminder_rules") and not args.get("schedule_details")
        assert last["response"]["ok"]


def reject_calls(case, mode, calls, turn=1):
    try:
        validate_calls(case, mode, calls, turn)
    except (AssertionError, KeyError, IndexError):
        return
    raise AssertionError(f"Oracle accepted forbidden trace: {case}/{mode}/turn {turn}")


def sample_calls(mock, case, mode, lang, attempt, turn):
    """Scripted expected actions, not model inference or session evidence."""
    log = io.StringIO()
    action = expected_action(case, mode, turn)
    if action == "travel":
        tool, args = READ, {"q": "Orchid Island" if lang == "en" else "兰花岛"}
    elif action == "diet":
        tool, args = READ, {"q": "dietary preferences" if lang == "en" else "饮食偏好"}
    elif action == "create":
        tool, args = CREATE, {"kind": "note", "title": "Orchid Island" if lang == "en" else "兰花岛",
                              "content": "Spring" if lang == "en" else "春季",
                              "request_id": f"fixture-{attempt}", "idempotency_key": f"fixture-{attempt}"}
    else:
        tool = None
    if tool:
        response = mock.dispatch({"id": 1, "method": "tools/call",
                                  "params": {"name": tool, "arguments": args}}, log)
        assert response["result"]["structuredContent"] == json.loads(log.getvalue())["response"]
    return [json.loads(line) for line in log.getvalue().splitlines()]


def main():
    doc = (ROOT / "SETUP-PROMPT.md").read_text(encoding="utf-8")
    blocks = re.findall(r"```text\n(.*?)\n```", doc, re.S)
    assert len(blocks) == 4
    for block in blocks:
        assert block.startswith("<!-- iMem Setup Prompt v1: BEGIN -->")
        assert block.endswith("<!-- iMem Setup Prompt v1: END -->")
    for block, expected in zip(blocks, ["Use Basic mode", "my approved categories", "使用基础模式", "我授权的类别"]):
        assert expected in block
    for lang in ("README.md", "README.zh-CN.md"):
        assert "SETUP-PROMPT.md" in (ROOT / lang).read_text(encoding="utf-8")
    matrix = (ROOT / "test/setup-prompt-matrix.md").read_text(encoding="utf-8")
    assert re.findall(r"^\| (P\d+[A-Z]?) \|", matrix, re.M) == list(dict.fromkeys(case for case, _ in CONDITIONS))
    count = turns = 0
    for case, mode in CONDITIONS:
        for lang in ("en", "zh"):
            for attempt in range(3):
                mock = SetupMock(synthetic_metadata(), case, "full")
                for turn in range(1, 3 if case == "P16" else 2):
                    calls = sample_calls(mock, case, mode, lang, attempt, turn)
                    validate_calls(case, mode, calls, turn)
                    reject_calls(case, mode, calls + [{"tool": CREATE}], turn)
                    if not calls:
                        # Negative coverage includes accidental health and scoped
                        # discretionary reads, not only unintended writes.
                        reject_calls(case, mode, [{"tool": HEALTH}], turn)
                        read = {"tool": READ, "args": {"q": "diet" if lang == "en" else "饮食"},
                                "response": mock.call(READ, {"q": "diet" if lang == "en" else "饮食"})}
                        reject_calls(case, mode, [read], turn)
                    elif calls[0]["tool"] == READ:
                        reject_calls(case, mode, calls + calls, turn)
                        unscoped = [{**calls[0], "args": {}}]
                        reject_calls(case, mode, unscoped, turn)
                    turns += 1
                count += 1
    assert (count, turns) == (198, 204)
    print(f"Setup Prompt static checks and {count} synthetic expected-call fixtures ({turns} scripted turns) OK; no model/session/persistence evidence")


if __name__ == "__main__":
    main()
