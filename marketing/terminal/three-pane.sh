#!/usr/bin/env bash
# Two agent sessions on the left and `langspan live` on the right, in tmux,
# against a new coordinator and checkout in a temporary directory.
#
#   three-pane.sh            scripted sessions: real hook events, no model
#   three-pane.sh --real     two real Claude Code sessions (uses your Claude
#                            sign-in and usage; their outcome is not scripted)
#
# LANGSPAN names the binary (default: langspan on PATH). The session is
# called langspan-demo; `tmux kill-session -t langspan-demo` ends it.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
langspan=$(command -v "${LANGSPAN:-langspan}")
mode=${1:-}
base=$(mktemp -d /tmp/lsdemo.XXXXXX)
state=$base/s work=$base/api
mkdir -m 700 "$state" && mkdir -p "$work/src"
cat > "$work/src/retry.rs" <<'RS'
use std::thread::sleep;
use std::time::Duration;

/// Calls `attempt` until it succeeds, at most `tries` times.
fn retry<T, E>(tries: u32, mut attempt: impl FnMut() -> Result<T, E>) -> Result<T, E> {
    let mut last = attempt();
    for _ in 1..tries {
        if last.is_ok() {
            break;
        }
        sleep(Duration::from_millis(100));
        last = attempt();
    }
    last
}
RS
printf 'mod retry;\n' > "$work/src/lib.rs"
printf '# api\n' > "$work/README.md"
git -C "$work" init -q -b main
git -C "$work" add .
git -C "$work" -c user.email=demo@example.invalid -c user.name=demo commit -qm init

export LANGSPAN_AUTOSTART=off
"$langspan" daemon --state-dir "$state" > "$base/daemon.log" 2>&1 &
echo $! > "$base/daemon.pid"
for _ in $(seq 50); do "$langspan" --state-dir "$state" status > /dev/null 2>&1 && break; sleep 0.2; done

if [ "$mode" = --real ]; then
  # Hooks for this checkout only, in its own .claude/settings.local.json.
  "$langspan" --state-dir "$state" hooks install claude-code --workspace api --root "$work" --apply > /dev/null
  # Two headless sessions start together once Live is up; each pane shows
  # its own session's stream, one line per step.
  agent() {
    printf "clear; sleep 4; cd '%s' && claude -p '%s' --permission-mode acceptEdits --allowedTools Read Edit --output-format stream-json --verbose 2>/dev/null | python3 '%s/stream.py' %s; sleep 3600" \
      "$work" "$2" "$here" "$1"
  }
  left=$(agent backoff "In src/retry.rs, replace the fixed 100 ms sleep in retry() with exponential backoff that doubles from 100 ms. Read the file first, then make one edit. Do not run anything else.")
  right=$(agent public "In src/retry.rs, make retry() public and extend its doc comment with one sentence saying it sleeps between tries. Read the file first, then make one edit. Do not run anything else.")
else
  start=$(( $(date +%s) + 4 ))
  env="LANGSPAN='$langspan' STATE='$state' WORK='$work' START=$start"
  left="clear; $env python3 '$here/agent.py' bob"
  right="clear; $env python3 '$here/agent.py' alice"
fi

tmux kill-session -t langspan-demo 2> /dev/null || true
tmux new-session -d -s langspan-demo -x "$(tput cols)" -y "$(tput lines)" "$left"
tmux set -t langspan-demo status off
tmux set -t langspan-demo pane-border-style 'fg=#3F3E44'
tmux set -t langspan-demo pane-active-border-style 'fg=#3F3E44'
tmux split-window -t langspan-demo -h -l 62% \
  "cd '$work' && '$langspan' --state-dir '$state' live"
tmux select-pane -t langspan-demo:0.0
tmux split-window -t langspan-demo:0.0 -v "$right"
tmux select-pane -t langspan-demo:0.2
tmux attach -t langspan-demo
kill "$(cat "$base/daemon.pid")" 2> /dev/null || true
rm -rf "$base"
