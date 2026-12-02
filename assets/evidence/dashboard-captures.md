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

## Closing: `live-held-write.webp`

LangSpan.dev's `docs/assets/dashboard/live/held-write.png` (the README's lead
image), converted to WebP with `cwebp -q 85` and otherwise unchanged. It is the
Live view from a real run of two Claude Code sessions in one temporary checkout
on 29 November 2026 (Claude Code 2.1.332, the agents' own sign-in folder, no
prompt answered): session B's `git add -A` is held because it would take
session A's uncommitted edit of `src/session.rs`. The run and the test that
made it are in LangSpan.dev's `docs/evidence/live-view-scenes/README.md`.

## Edited shipping story: `dashboard-story-{desktop,mobile}.{webm,mp4,webp}`

**21 seconds at 24 fps.** Rendered from repository-owned evidence, not a new
uninterrupted agent session. The film permanently says
**“Edited from separate real runs”** and
**“A documented shipping path, not one continuous session.”** Each segment is
a different recorded event or historical snapshot:

| Cut | Time in film | Actual source | What may be claimed |
| --- | --- | --- | --- |
| Agents working | 0–5.5 s | The first 5.5 seconds of the archived Live film from source time 10 s: `dashboard-live-replay-dark.webm`, recorded 30 Nov 2026 | Concurrent reads and edits in LangSpan's own shared checkout. The original capture is already 10× real time. |
| Held write | 5.5–10.5 s | `live-held-write.webp`, from the **separate** two-Claude-session run of 29 Nov 2026 | A commit that would take another session's uncommitted edit was held. This is **not** shown as being caused by the first clip. |
| Checks and release | 10.5–15 s | [LangSpan.dev PR #1034](https://github.com/Langspan/LangSpan.dev/pull/1034/checks) and [v0.35.0](https://github.com/Langspan/LangSpan.dev/releases/tag/v0.35.0) | Eleven changes merged, all four GitHub workflows passed, and v0.35.0 was published. These facts come from an editorial proof card, **not** an invented dashboard capture or the held-write run. |
| Before/after delivery | 15–21 s | `dashboard-value-before-dark.webp` and `dashboard-value-after-dark.webp`, separately taken on 30 Nov 2026 (details above) | Eleven changes waiting before v0.21.0 and none waiting afterward, with six features and five fixes in the released version. These are two authentic snapshots, **not** time-lapse footage of the transition. |

The visual never claims that the first, second, third and fourth cuts are one
feature or one continuous workflow. The title describes the *product responsibility*
to coordinate and verify before delivery, not an observed causal chain in this film.

**Rendering:** `python3 marketing/scripts/render-dashboard-story.py`. The
script uses Pillow/CairoSVG and FFmpeg, copies pixels from the listed real assets,
and adds editorial titles and source labels outside the captures. Recording
dates stay in this evidence file, not in the film's editorial captions.
For the before/after segment, the mobile cut crops each original snapshot to
its complete waiting-and-release column (`x=0..752`, `y=355..940`), avoiding
truncated text from the neighboring dashboard card. The desktop cut keeps the
full-width release comparison. It does not
generate fictitious agent actions, alter dashboard numbers, or recolor captured
product states. The 1280×720 desktop and 720×900 phone versions share one
21-second clock and have matching WebM/MP4 encodes and static WebP posters.

The render action [finished successfully](https://github.com/Langspan/langspan.github.io/actions/runs/46956662267).
The automated renderer verifies that each video reports a duration of
21.000 seconds and produces nonempty WebM, MP4 and WebP outputs. Source-only
tests do **not** replace a visual check of the film on actual browsers/devices.
