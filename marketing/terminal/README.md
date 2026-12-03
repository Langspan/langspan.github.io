# Terminal recordings

Two agent sessions on the left and `langspan live` on the right, in tmux,
against a new coordinator and Git checkout in a temporary directory.

**Label: Simulated.** The default run is not a model. `agent.py` sends the
hook events a Claude Code session would send, at fixed times, through
LangSpan's real hook command, and prints the coordinator's actual reply; the
refusal text in the lower pane is LangSpan's own. Label it **Simulated**
wherever it is shown. `three-pane.sh --real` starts two real Claude Code
sessions instead, with hooks installed in the temporary checkout only; that
run uses the owner's Claude sign-in and usage, and its outcome is not
scripted.

## Real run

`real.tape` records `three-pane.sh --real`: two real, headless Claude Code
sessions (`claude -p`, edits accepted, Read and Edit only) started together
in the temporary checkout, each asked to change `retry()` in
`src/retry.rs` after reading the file, with `langspan live` beside them.
`stream.py` shows each session's own stream one line per step and adds
nothing. The outcome isn't scripted. On December 3, 2026 one session saved
first, LangSpan held the other's edit because the file had changed since it
read it, and that session read it again and saved; the homepage's Held and
closing images are a frame of that recording (provenance in
`assets/evidence/dashboard-captures.md`). It uses the owner's Claude sign-in
and usage.

```sh
LANGSPAN=/path/to/langspan vhs marketing/terminal/real.tape
```

## Clock of the scripted run

Seconds from the agents' start (4 s after launch; the tape shows from 4 s):

| t | bob (upper pane) | alice (lower pane) |
| --- | --- | --- |
| 2 | reads `src/retry.rs` | |
| 3 | | reads `src/retry.rs` |
| 4 | starts editing it (holds it) | |
| 6 | | edit refused: held by bob |
| 13 | saves | |
| 15 | | reads it again |
| 16 | reads `README.md` | |
| 17 | | edits and saves |

The tape shows the Overview for 7 s, Lanes for 14 s, the lower session's
steps in words for 4 s and the refusal for 4 s: about 30 s in all.

## Render

Needs `vhs` and `tmux` (`brew install vhs tmux`) and a LangSpan build with the
redesigned Live (LangSpan.dev#1077). From the site root:

```sh
LANGSPAN=/path/to/langspan bash marketing/terminal/render.sh
```

It writes `marketing/terminal/out/three-pane.mp4` and `.gif` (kept out of
Git) at 1920 × 1080, 24 fps, Menlo 17 px.

## Not done yet

This is a draft. It has not been through the
[motion standard](../../.agents/skills/langspan-motion/SKILL.md)'s checks:
no freeze detection against the clock above, no phone cut (text here is about
17 px, under the 28 px the phone cut needs), no reviewer or phone playback.
Nothing here is published.
