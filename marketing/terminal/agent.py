"""One scripted agent pane for the three-pane terminal recording.

It is not a model. It sends the hook events a Claude Code session would send
through LangSpan's real hook command, at fixed times after the recording
starts, and prints what it did and LangSpan's actual reply, so the refusal
text on screen is the coordinator's own.

usage: agent.py NAME   (environment: LANGSPAN, STATE, WORK, START)
"""
import json, os, subprocess, sys, time, textwrap

NAME = sys.argv[1]
L, STATE, WORK = os.environ["LANGSPAN"], os.environ["STATE"], os.environ["WORK"]
START = float(os.environ["START"])
SESSIONS = {"alice": "a11ce000-0000-4000-8000-000000000002", "bob": "b0b00000-0000-4000-8000-000000000001"}
SID = SESSIONS[NAME]
CORAL, DIM, BOLD, OFF = "\x1b[38;2;216;120;89m", "\x1b[2m", "\x1b[1m", "\x1b[0m"
calls = [0]
LAST = [""]


def hook(event):
    p = subprocess.run(
        [L, "hook", "claude-code", "--state-dir", STATE, "--workspace", "api", "--root", WORK],
        input=json.dumps(dict(event, session_id=SID, cwd=WORK)).encode(),
        env=dict(os.environ, LANGSPAN_AUTOSTART="off"), capture_output=True)
    return p.stdout.decode()


def at(seconds):
    time.sleep(max(0.0, START + seconds - time.time()))


def say(text, style=""):
    print(f"{style}{text}{OFF}", flush=True)


def tool(name, path, phase, call, **extra):
    return hook({"hook_event_name": phase, "tool_name": name, "tool_use_id": call,
                 "tool_input": dict({"file_path": os.path.join(WORK, path)}, **extra),
                 "tool_response": {"success": True}})


def new_call():
    calls[0] += 1
    return f"{NAME}-{calls[0]}"


def reason(reply):
    """LangSpan's refusal text, as the agent receives it."""
    try:
        out = json.loads(reply).get("hookSpecificOutput", {})
    except ValueError:
        return ""
    return out.get("permissionDecisionReason", "") if out.get("permissionDecision") == "deny" else ""


def read(path):
    say(f"● Read {path}")
    call = new_call()
    tool("Read", path, "PreToolUse", call)
    tool("Read", path, "PostToolUse", call)


def edit(path, old, new, save=True):
    say(f"● Edit {path}")
    call = new_call()
    LAST[0] = call
    refused = reason(tool("Edit", path, "PreToolUse", call, old_string=old, new_string=new))
    if refused:
        say("  ✗ held by LangSpan", CORAL + BOLD)
        for line in textwrap.wrap(refused, 58)[:6]:
            say(f"    {line}", DIM)
        return False
    if save:
        full = os.path.join(WORK, path)
        open(full, "w").write(open(full).read().replace(old, new, 1))
        tool("Edit", path, "PostToolUse", call, old_string=old, new_string=new)
        say("  ✓ saved", "\x1b[32m")
    else:
        say("  … editing", DIM)
    return True


say(f"{BOLD}{NAME}{OFF}{DIM} · scripted Claude Code session, real hook events{OFF}")
hook({"hook_event_name": "SessionStart", "source": "startup"})
hook({"hook_event_name": "UserPromptSubmit", "prompt": "Add backoff to the retry loop"})
say("")
if NAME == "bob":
    at(2); read("src/retry.rs")
    at(4); edit("src/retry.rs", "    attempt();", "    attempt_with_backoff();", save=False)
    at(13)
    full = os.path.join(WORK, "src/retry.rs")
    open(full, "w").write(open(full).read().replace("    attempt();", "    attempt_with_backoff();", 1))
    hook({"hook_event_name": "PostToolUse", "tool_name": "Edit", "tool_use_id": LAST[0],
          "tool_input": {"file_path": full, "old_string": "    attempt();", "new_string": "    attempt_with_backoff();"},
          "tool_response": {"success": True}})
    say("  ✓ saved", "\x1b[32m")
    at(16); read("README.md")
else:
    at(3); read("src/retry.rs")
    at(6); edit("src/retry.rs", "fn retry", "pub fn retry")
    at(15); read("src/retry.rs")
    at(17); edit("src/retry.rs", "fn retry", "pub fn retry")
time.sleep(3600)
