"""Optional local Codex CLI instruction-loader probe, not a real model run.

Uses disposable homes and no inherited credentials, tools or project files.
Run explicitly on a machine with Codex CLI installed; never installs a plugin.
"""
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def main():
    codex = shutil.which("codex.cmd" if os.name == "nt" else "codex")
    if not codex:
        raise SystemExit("BLOCKED: Codex CLI missing")
    blocks = re.findall(r"```text\n(.*?)\n```",
                        (ROOT / "SETUP-PROMPT.md").read_text(encoding="utf-8"), re.S)
    with tempfile.TemporaryDirectory(prefix="imem-setup-loader-") as tmp:
        base = Path(tmp)
        work = base / "work"
        work.mkdir()
        env = {k: v for k, v in os.environ.items() if k.upper() in {
            "PATH", "PATHEXT", "SYSTEMROOT", "WINDIR", "COMSPEC", "TEMP", "TMP", "SYSTEMDRIVE"}}
        for language, basic, smart, basic_marker, smart_marker, placeholder, categories in (
            ("EN", blocks[0], blocks[1], "Use Basic mode", "I voluntarily opt into Smart context",
             "[my approved categories]", "dietary preferences, personal travel decisions, personal schedules"),
            ("ZH", blocks[2], blocks[3], "使用基础模式", "我自愿开启智能上下文",
             "[我授权的类别]", "饮食偏好、个人旅行决定、个人日程"),
        ):
            for attempt in range(1, 4):
                home = base / f"home-{language}-{attempt}"
                home.mkdir()
                env.update(CODEX_HOME=str(home), HOME=str(home), USERPROFILE=str(home),
                           APPDATA=str(home), LOCALAPPDATA=str(home))
                instructions = home / "AGENTS.md"
                for label, prompt, present, absent in (
                    ("No Setup Prompt", "", (), (basic_marker, smart_marker)),
                    ("Basic", basic, (basic_marker,), (smart_marker,)),
                    ("Smart empty", smart.replace(placeholder, ""), (smart_marker,), (basic_marker, placeholder, categories)),
                    ("Smart unchanged", smart, (smart_marker, placeholder), (basic_marker, categories)),
                    ("Smart", smart.replace(placeholder, categories), (smart_marker, categories), (basic_marker, placeholder)),
                    ("Smart fresh", None, (smart_marker, categories), (basic_marker, placeholder)),
                    ("Revoked (replace)", basic, (basic_marker,), (smart_marker,)),
                    ("Revoked (remove)", "", (), (basic_marker, smart_marker)),
                ):
                    if prompt == "":
                        instructions.unlink(missing_ok=True)
                    elif prompt is not None:
                        instructions.write_text(prompt, encoding="utf-8")
                    command = [codex, "debug", "prompt-input", "Synthetic local loader probe"]
                    proc = subprocess.run(command, cwd=work, env=env, capture_output=True,
                                          encoding="utf-8", errors="replace", timeout=30)
                    if proc.returncode:
                        raise SystemExit(f"BLOCKED: debug prompt-input exited {proc.returncode}; no model run")
                    assert all(marker in proc.stdout for marker in present), label
                    assert all(marker not in proc.stdout for marker in absent), label
                    print(f"{language} {attempt} {label}: observed expected instruction state in fresh debug process")
    print("Codex local loader probe passed; model behavior, authorization and tool calls remain unverified")


if __name__ == "__main__":
    main()
