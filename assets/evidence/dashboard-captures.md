# Dashboard captures on the home page

The home page's dashboard section shows LangSpan's dashboard, captured from
real runs on the owner's Mac. Nothing was staged or edited; each
image is a crop of one capture at 2x, made with Playwright 1.65.1 Chromium and
`cwebp -q 82`. No image shows a home-directory path, an email address or a
token; each capture's page text was checked for them.

## Live: `dashboard-live-replay-{light,dark}.{webm,mp4,webp}`

A time-lapse of the Live view, captured on 30 November 2026 from 03:12:37 to
03:18:35 UTC.

- Dashboard: langspan 0.21.0 from npm (`langspan@0.21.0`, binary SHA-256
  `c8596093…bde2ef8`), run read-only with
  `LANGSPAN_AUTOSTART=off` against the coordinator of LangSpan's own shared
  checkout (langspan 0.15.0, never restarted), `--root` at a fresh clone of
  Langspan/LangSpan.dev.
- Light and dark pages were opened together at 1440x900 CSS px, device scale
  1.5, and the `#live-view` element was saved every 2 seconds, 180 frames
  each. Nothing was clicked; the view followed the newest work by itself.
- The film plays the frames at 5 per second (ten times speed), padded at the
  bottom with the band colour to the tallest frame (the view grows as lanes
  join), scaled to 1600x878, with the last frame held for 3 seconds: 39
  seconds, 30 fps, VP9 WebM and H.264 MP4. The poster is the last frame.
- Shows: lanes `trunk` to `trunk (4)` (Claude Code) reading and editing files
  such as `coordination/rework.py`, `hook/admit.rs` and `tests/...`; the
  view ends at 4 agents active and 0 writes held in the last 10 minutes. The
  page text of every frame was checked for home paths, email addresses and
  tokens; none appear.

## Moments: `dashboard-moments-{73..78}-{light,dark}.webp`

Six scenes in a row, 73 to 78 of 178, from the same dashboard and
coordinator, captured on 30 November 2026 at about 03:14 UTC by pressing Next:
Briefed (event 372716), Briefed (372720), Heard a change (372721), Briefed
(372724), Heard a change (372725), Briefed (372743). Each image is the
Moments panel at device scale 1.5, cropped to 760 px wide; its Sessions line
(the host session IDs) and its Previous and Next buttons are cut out, nothing
else is changed. The page steps through them in order.

## Value: `dashboard-value-{before,after}-{light,dark}.webp`

The Value view of Langspan/LangSpan.dev as the repository stood just before
and just after v0.21.0 shipped, both measured on 30 November 2026 at 03:19
UTC with the same 0.21.0 dashboard (read-only, `LANGSPAN_AUTOSTART=off`).

- Two clones of Langspan/LangSpan.dev, with `langspan.dashboardLanded` set to
  `origin/trunk` and `origin/trunk` at `eedab1a`. Before: `origin/main` at
  `c54973c` (#849 merged) and tags through v0.20.0. After: `origin/main` at
  `656c319` (#850 merged) and tags through v0.21.0. The refs and tags are the
  repository's own; see `delivery-v0.21.0.json`.
- Viewport 800x760 CSS px at device scale 2. Each image is the "Value
  delivered" card from its title down through the last whole release row,
  1504x1250 px; the after image is cut 14 px higher, at its own row edge, and
  padded with the card colour.
- Shows: before, 11 changes waiting for a release (6 features and 5 fixes),
  newest release v0.20.0; after, nothing waits and v0.21.0 carries the 6
  features and 5 fixes. Both were measured at 03:19 UTC, so the 24-hour
  totals and the age of the oldest waiting change count back from then.
- The view doesn't name its repository, so the text beside it does.

## Held: two Claude Code sessions in LangSpan Live

`live-held-edit.webp` (the Held step) and `live-lanes-held.webp` (the closing
image) are one frame, 23.5 s into a VHS recording of the tape `real.tape`
(with `three-pane.sh` and `stream.py`, in langspan.github.io#63) on December 3, 2026 (macOS arm64,
VHS with Menlo 17 px at 1920 × 1080). The Held image is the top 1920 × 960 of
the frame; the closing image is LangSpan Live's pane alone (1160 × 580 from
x 745). Both are scaled to 1280 × 640 and converted with `cwebp -q 90`.

The run: `three-pane.sh --real` made a new Git checkout and coordinator in a
temporary directory, installed LangSpan's Claude Code hooks for that checkout
only, and started two real, headless Claude Code 2.1.335 sessions together
(`claude -p`, edits accepted, Read and Edit only), each asked to change
`retry()` in `src/retry.rs` after reading the file. Each left pane shows its
session's own stream, one line per step (`stream.py` reformats it and adds
nothing); the right pane is `langspan live`, built from LangSpan.dev after
v0.44.0. The outcome was not scripted: one session saved first; LangSpan held
the other's edit because the file had changed since it read it ("LangSpan
stale source. These files changed after this session last read them"); that
session read the file again and saved. Both changes are in the final file.
No model output other than the sessions' own appears in the frame.

The earlier Held and closing image, `live-held-write.webp` (the web Live view
of a held commit, 29 November 2026; LangSpan.dev's
`docs/evidence/live-view-scenes/README.md`), was retired from the page on
December 3, 2026.

## Setup walkthrough: `onboarding.{webm,mp4}`, poster and captions

A VHS recording (1488 × 670, 25 fps, 26.8 s) of bare `langspan`, built from
LangSpan.dev after v0.44.0, in a throwaway home on macOS arm64 on December 3,
2026: a Claude Code folder and a new Git checkout, and a stand-in `launchctl`
on `PATH` that starts the coordinator for that home, so nothing was
registered with launchd. Setup detects Claude Code, lists the files, applies
them and starts the coordinator. Sixteen seconds in, one Claude Code
`SessionStart` event is sent through the hook command setup installed, as a
fresh session would; the check shows Observed. No Claude Code session ran,
so the MCP briefing stays Waiting. The recording continues and opens
LangSpan Live. The poster is the frame at 6 s; the captions are timed to the
recording's screen changes. It replaces the Codex on Linux walkthrough.

## Held, passed, shipped: the `ship` replay

The 21-second edited film that stood here was retired on December 3, 2026. It
held four stills behind fades to black, drew its CI result as a card rather than
showing a record, and repeated the Value replay below it. Its place is a
three-step replay on the page's own scene clock (`marketing/motion/scenes/timing.json`,
scene `ship`: beat 2.4 s, hold 4.0 s), labelled **Recorded** on each moment:

| Step | Source | What may be claimed |
| --- | --- | --- |
| Held | `live-held-edit.webp` (above), the separate two-Claude-session run | A session's edit was held because the file changed after it read it; it read the file again and saved. |
| Passed | GitHub's checks for [PR #1034](https://github.com/Langspan/LangSpan.dev/pull/1034/checks), frozen in `ship-v0.35.0.json` | 22 jobs across five workflows passed and none failed; three report jobs were skipped. Eight finished after the merge, all before publication. |
| Shipped | [v0.35.0](https://github.com/Langspan/LangSpan.dev/releases/tag/v0.35.0), frozen in `ship-v0.35.0.json` | Published with #1034's 11 changes, 18 minutes after its last check passed. |

The held run and the #1034 promotion are separate; the page says so. Recording
dates stay in this file and the evidence JSON, not on the page.
