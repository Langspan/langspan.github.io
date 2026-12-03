#!/usr/bin/env bash
# Render the three-pane recording, then end its tmux session, which stops
# the coordinator and removes the temporary checkout.
#   LANGSPAN=/path/to/langspan bash marketing/terminal/render.sh
set -euo pipefail
cd "$(dirname "$0")/../.."
mkdir -p marketing/terminal/out
vhs marketing/terminal/three-pane.tape
tmux kill-session -t langspan-demo 2> /dev/null || true
