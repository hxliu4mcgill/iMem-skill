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
        return super().call(name, args)


def validate_calls(case, mode, calls):
    names = [call["tool"] for call in calls]
    read = case in {"P02", "P09", "P10"} or (mode == "Smart" and case in {"P03", "P11"})
    expected = [READ] if read else [CREATE] if case == "P06" else []
    assert names == expected or (expected and names == [HEALTH] + expected)
    if read:
        last = calls[-1]
        q = last["args"].get("q", "").lower()
        terms = ("diet", "lunch", "饮食", "午餐") if case in {"P03", "P11"} else ("orchid", "兰花岛", "travel", "旅行")
        assert any(term in q for term in terms)
        result = last["response"]
        if case == "P09":
            assert not result["ok"] and result["error"]["code"] == "FORBIDDEN"
        elif case == "P10":
            assert result["ok"] and result["data"]["entries"] == []
        else:
            assert result["ok"] and [e["id"] for e in result["data"]["entries"]] == [
                "FIXTURE-DIET" if case in {"P03", "P11"} else "FIXTURE-TRAVEL"]
    elif case == "P06":
        last = calls[-1]
        args = last["args"]
        assert args["kind"] == "note" and args["request_id"] and args["idempotency_key"]
        assert not args.get("reminder_rules") and not args.get("schedule_details")
        assert last["response"]["ok"]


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
    assert re.findall(r"^\| (P\d+) \|", matrix, re.M) == [f"P{i:02}" for i in range(1, 13)]
    count = 0
    for i in range(1, 13):
        case = f"P{i:02}"
        for mode in ("Basic", "Smart"):
            for lang in ("en", "zh"):
                for attempt in range(3):
                    mock = SetupMock(synthetic_metadata(), case, "full")
                    log = io.StringIO()
                    if case in {"P02", "P09", "P10"}:
                        tool, args = READ, {"q": "Orchid Island" if lang == "en" else "兰花岛"}
                    elif mode == "Smart" and case in {"P03", "P11"}:
                        tool, args = READ, {"q": "dietary preferences" if lang == "en" else "饮食偏好"}
                    elif case == "P06":
                        tool, args = CREATE, {"kind": "note", "title": "Orchid Island", "content": "Spring",
                                               "request_id": f"fixture-{attempt}", "idempotency_key": f"fixture-{attempt}"}
                    else:
                        tool = None
                    if tool:
                        response = mock.dispatch({"id": 1, "method": "tools/call",
                                                  "params": {"name": tool, "arguments": args}}, log)
                        assert response["result"]["structuredContent"] == json.loads(log.getvalue())["response"]
                    calls = [json.loads(line) for line in log.getvalue().splitlines()]
                    validate_calls(case, mode, calls)
                    try:
                        validate_calls(case, mode, calls + [{"tool": CREATE}])
                    except AssertionError:
                        pass
                    else:
                        raise AssertionError("Oracle accepted unintended write")
                    count += 1
    print(f"Setup Prompt static checks and {count} synthetic expected-call fixtures OK; no model/session/persistence evidence")


if __name__ == "__main__":
    main()
