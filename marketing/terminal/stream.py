"""Show a headless Claude Code session's stream-json as one line per step.

Reads `claude -p --output-format stream-json --verbose` on standard input
and prints each tool call, each tool result that failed (such as an edit
LangSpan held, with LangSpan's own words), each save and the agent's last
words. It only reformats what the session sent; it adds nothing.

usage: claude -p PROMPT --output-format stream-json --verbose | stream.py NAME
"""
import json, os, sys, textwrap

CORAL, DIM, BOLD, GREEN, OFF = "\x1b[38;2;216;120;89m", "\x1b[2m", "\x1b[1m", "\x1b[32m", "\x1b[0m"
name = sys.argv[1] if len(sys.argv) > 1 else "agent"
width = max(40, os.get_terminal_size().columns - 6) if sys.stdout.isatty() else 60
root = os.getcwd() + "/"
pending = {}


def say(text, style=""):
    print(f"{style}{text}{OFF}", flush=True)


def short(path):
    path = str(path)
    for prefix in (root, "/private" + root):
        if path.startswith(prefix):
            return path[len(prefix):]
    return path


say(f"{BOLD}{name}{OFF}{DIM} · Claude Code, headless{OFF}")
say("")
for line in sys.stdin:
    try:
        event = json.loads(line)
    except ValueError:
        continue
    message = event.get("message") or {}
    content = message.get("content") if isinstance(message.get("content"), list) else []
    if event.get("type") == "assistant":
        for part in content:
            if part.get("type") == "tool_use":
                target = part.get("input", {}).get("file_path", "")
                pending[part.get("id")] = part.get("name")
                say(f"● {part.get('name')} {short(target)}")
    elif event.get("type") == "user":
        for part in content:
            if part.get("type") != "tool_result":
                continue
            tool = pending.get(part.get("tool_use_id"))
            text = part.get("content")
            text = text if isinstance(text, str) else " ".join(
                c.get("text", "") for c in text or [] if isinstance(c, dict))
            if part.get("is_error"):
                say("  ✗ held by LangSpan" if "LangSpan" in text else "  ✗ failed", CORAL + BOLD)
                reason = text.split("hook error:", 1)[-1].strip()
                for row in textwrap.wrap(reason, width)[:5]:
                    say(f"    {row}", DIM)
            elif tool in ("Edit", "Write"):
                say("  ✓ saved", GREEN)
    elif event.get("type") == "result":
        words = (event.get("result") or "").strip().splitlines()
        if words:
            say("")
            for row in textwrap.wrap(words[0], width)[:3]:
                say(row, DIM)
