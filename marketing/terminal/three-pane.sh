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
printf 'fn retry() {\n    attempt();\n}\n' > "$work/src/retry.rs"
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
  # Hooks for this checkout only, in its own .claude/settings.json.
  "$langspan" --state-dir "$state" hooks install claude-code --workspace api --root "$work" --apply > /dev/null
  left="cd '$work' && claude 'Add exponential backoff to retry() in src/retry.rs'"
  right="cd '$work' && claude 'Make retry() in src/retry.rs public and document it'"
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
