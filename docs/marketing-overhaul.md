# Marketing page: shared awareness in motion

Reviewed November 25, 2026.

## Design decision

The previous page had a sound mission but asked visitors to read several
explanations before seeing the useful coordination behavior. This redesign
leads with a visible shared-work story, follows it with one substantial
interactive example, and then explains where LangSpan fits and how to try it.

The page keeps the approved headline, **Your agents. On the same page.**
The primary audience is a team building connected parts of a project with
coding agents. One person running several agents remains a useful entry point.

The sequence is:

1. A split hero: product promise beside three agent sessions and the local
   LangSpan hub. A file update reaches another session's next prompt.
2. The recognizable team problem: “I'll take that.” / “It's already done.”
3. A dark, focused Stageshow demonstration: A holds a file, B's overlapping
   request is refused, B chooses a different test file, and separate work can
   continue. A is still working in the final frame.
4. Three scopes: one checkout, separate worktrees, and opt-in updates between
   machines. These are different coordination boundaries.
5. The mission: keep people contributing expertise and review while their
   agents write more code.
6. Source setup, evidence, practical questions, and a clear next action.

The supplied logo paths and outlined wordmark remain unchanged. The palette
uses warm white `#F4F3EF`, near-black `#151513`, slate `#3F3E44` and coral
`#D87859`. Darker coral text and muted text variants preserve readability.
Typography, spacing and motion follow the installed Impeccable guidance.

## Motion sources and implementation

### Stageshow

The primary demonstration uses actual selectively vendored React components
from [benjitaylor/skills](https://github.com/benjitaylor/skills/tree/299140fafd08df55a9c234e610c3f64af3f45531/stageshow),
pinned to `299140fafd08df55a9c234e610c3f64af3f45531`.

`Stage`, `Window`, `Prompt`, `Code`, `Roll` and `Collapse` supply the scene
composition and motion primitives. A documented controlled-state extension
lets the LangSpan scene own its playback clock. Source, licenses, hashes and
build instructions are in [demo-src](../demo-src/README.md).
No third-party product logos or upstream example artwork are included.

The built `assets/coordination-demo.js` is self-contained and loaded only as
the section approaches the viewport. Its current gzip size is approximately
102 KB. React, ReactDOM and esbuild are pinned in the lockfile. The source
build is isolated to this component; GitHub Pages serves committed static
files without a build step.

The demonstration plays once over 14.3 seconds and ends on the complete
outcome. Play/Pause, Replay and four manual scene buttons remain available.
Reduced motion and `?motion=static` show the complete poster with manual steps.
A separate compact composition stacks the actors instead of shrinking the
wide scene into an unreadable miniature.

### living-canvas

The hero is an original implementation informed by the
[living-canvas skill](https://github.com/shouvik12/living-canvas/tree/14a4a4f160d951d9745090a8c7f4822edd32bb18),
pinned to `14a4a4f160d951d9745090a8c7f4822edd32bb18`.
It follows the skill's one-transformation story, readable-still-frame and
deterministic-render guidance. No upstream runtime code is copied.

`assets/shared-work-canvas.js` draws paths and moving file notices between
measured DOM anchors. The labels and approved artwork remain in HTML. The
15-second sequence shows a local work update, its delivery at another
session's next prompt, and independent activity in the same project.

The renderer caps device pixel ratio at 2, caches geometry, pauses offscreen
or when the document is hidden, and renders a complete static state for
reduced motion. It exposes `window.LangSpanCanvas.render(seconds)` for
deterministic future captures; no video export is included in this change.

### Motion

The existing locally vendored Motion mini 14.14.0 adds restrained section
entrances. Elements are never hidden by default. The persistent header control
pauses the canvas, demonstration and active entrance effects together. The
choice is remembered for the browser tab's session. Reduced-motion preference
and the explicit static URL take precedence over automatic playback.

## Product truth

Copy was checked against core commit
[`0cc300b9ba8d6be5662205b4a8415812b90fe958`](https://github.com/Langspan/LangSpan.dev/tree/0cc300b9ba8d6be5662205b4a8415812b90fe958),
especially [mission](https://github.com/Langspan/LangSpan.dev/blob/0cc300b9ba8d6be5662205b4a8415812b90fe958/docs/mission.md),
[implementation status](https://github.com/Langspan/LangSpan.dev/blob/0cc300b9ba8d6be5662205b4a8415812b90fe958/docs/IMPLEMENTATION_STATUS.md),
[usage](https://github.com/Langspan/LangSpan.dev/blob/0cc300b9ba8d6be5662205b4a8415812b90fe958/docs/usage.md),
and the CLI definitions. The release list was empty during the audit.

- Both major visuals are authored illustrations, not recordings or evidence
  of measured productivity gains. They do not contact agents or a daemon.
- The refusal example is a supported edit in one checkout while a valid hold
  exists. Host permissions remain in charge of execution.
- The agent chooses a different task. LangSpan does not invent or assign it.
- Arbitrary shell writes and edits approved after expiry can still proceed.
- Remote Git-ref sharing is opt-in and advisory. It never supplies a local
  denial. The page does not imply a streaming cross-machine lock service.
- Native Claude Code and Codex evidence exists, but simultaneous mixed-host
  conflicts and comparative team outcomes remain unverified. Cursor
  live-host verification and a repeat Antigravity run remain open.
- Current status reports additional linked-worktree behavior; the website
  no longer repeats the older blanket statement that all live worktree use
  is unverified. The implementation status holds the evidence distinctions.
- The installation path is a Linux/macOS source build. There is no invented
  binary download or Homebrew command.

## Verification performed

- Production Stageshow bundle rebuilt successfully with the pinned source
  dependencies; all three new/updated JavaScript entry points pass syntax
  checks.
- Local asset targets and fragment links resolve; one H1 and no duplicate
  IDs were found. The approved brand directory matches the baseline Git blob
  hashes byte-for-byte.
- Browser review covered the desktop layout and 390px, 320px and 768px frame
  layouts. The narrow frames include browser scrollbars and are layout
  emulations, not claims of physical iPhone or Android testing.
- The 320px and 768px frame checks found no horizontal document overflow.
- Tested manual scene selection, replay, local pause, global pause and resume.
  The header pause set `data-motion-paused=true` and stopped the demo clock.
- Tested the source setup tabs with mouse and ArrowLeft keyboard navigation.
  Copied the daemon command and read back the exact clipboard value.
- Verified `?motion=static` shows the completed scene and keeps manual scene
  selection available. A sandboxed iframe with scripts disallowed retained
  readable product copy, the complete static coordination example, both
  setup commands and native disclosures.
- Fixed an observed compact-scene clipping issue. The host-permission note
  now ends approximately 9px inside Agent A's terminal at the reviewed 390px
  frame size.
- An independent source review found and resolved stale fallback wording and
  insufficient contrast in informative notes and controls.

The operating system's reduced-motion setting and physical mobile devices
were not changed or tested. The explicit static route, source logic and
canvas lifecycle harness cover the fallback path. The upstream Stageshow
Playwright film script was not run; browser inspection used the environment's
approved browser tool. Browser extension metadata errors were present in the
review environment and are separate from page code.

## Maintenance

Edit the page in `index.html`, layout in `assets/site.css`, and page controls
in `assets/site.js`. Rebuild the demonstration after editing `demo-src`:

```sh
cd demo-src
npm ci --ignore-scripts
npm run build
```

Commit the generated bundle alongside its source. Do not publish development
dependencies, local preview wrappers or baseline snapshots. The older
team-story assets remain in repository history/context but are no longer
loaded by the page. CNAME and the existing Pages hosting remain unchanged.

## Semantic awareness refinement

Add a source-aware coordination section between the clean-merge problem and external research. The original semantic-conflict repair remains a hypothetical illustration. Use a same-checkout TypeScript signature change with a mismatched argument count, grounded in v0.1.0 ADRs 0008 and 0029 and the tagged break-alert tests. The HTML/SVG illustration is a finite one-shot reveal using existing visibility and motion controls; all labels and conclusions remain present without scripts. The source index matches names, not resolved dependencies; the resulting alert is advisory. The four-part architecture groups semantic awareness and coordination inside LangSpan, leaving execution and verification in the existing workflow. The six existing Stageshow scenes, hero, media, release downloads and real dashboard evidence are preserved. The release-binary review exercises the new illustrated signature change in an isolated temporary Git project with constructed hook events. It checks admission, real advisory context, once-per-notice behavior and a compatible call that does not alert. No model runs; the script does not execute or repair the proposed caller. Validate the canonical story, five widths, accessibility, global/reduced motion, no-script fallback, binary scenario and production deployment. Do not claim a live-host rename or cross-worktree symbol demonstration.

## Experience refinement — November 25, 2026

The approved preview extends the existing homepage rather than replacing the
production Stageshow island. The brand SVGs, 2/6/10 topology, original semantic
Git reproduction, six capability scenes, dashboard evidence, film, release
archives and current installation steps remain intact.

- The hero names the engineering outcome and uses concrete developer language.
- Semantic scope controls distinguish released local argument-count notices,
  proposed linked-worktree signatures (#44), and exploratory cross-machine
  semantic metadata (not included in #44).
- Architecture scope and evidence selection expose the boundaries of each
  implementation and observation.
- The benchmark explorer models the proposed K1 protocol (#172): 2, 5, 10
  sessions, five task families, three comparison arms, one integration oracle,
  a seekable 12-second protocol, selectable metric definitions, and an
  illustrative manifest with null results. No benchmark runs in the browser.
- The planned setup preview (#159) only illustrates the proposed workflow. The
  existing released setup remains the only installation instructions.

The new enhancements live in assets/experience.css and assets/experience.js.
They use the existing brand tokens and locally vendored Motion mini for
short state transitions, plus deterministic browser playback for the protocol.
Stageshow's generated bundle and vendored source are unchanged. The benchmark
scene is original browser code informed by the previously reviewed Stageshow,
Living Canvas, Better Motion and Impeccable guidance, not a new Stageshow React
component. No new external dependencies or remote scripts are introduced.

The review suite now exercises the new selectors, unmeasured outcomes, scope
changes, manifest, setup, reduced motion and no-JavaScript fallback. Repository
CI is the required rendered-browser validation; the implementation environment
cannot clone GitHub or retrieve the production bundle over its network. Do not
claim a fresh passing production build until the branch checks complete.

## Source-build copy refresh — November 26, 2026

Compared website commit 0f4e1788 with core commit efa5f8b7.
The latest published binary remains v0.1.0. Update the existing semantic
scope, dashboard proof, benchmark, verification and setup copy without
changing styling, layout, animation clocks or the generated Stageshow bundle.
Preserve released evidence and distinguish implementation on main from a
released capability. K1's implemented task families are rename_vs_new_caller
and contradictory_defaults; the worktrees arm now uses isolated clones.
The first 12-trial pilot did not establish efficacy, and dry runs are not
model evidence. No results are invented. The setup preview no longer shows
the unpublished Homebrew tap as an installation step. Keep the v0.1.0
installation path unchanged. Sources: core PRs #178, #179, #180, #184,
#197, #190, #192, #199 and #183; benchmark README, tasks.py and ADR 0035.

## Checklist Design refinement — November 26, 2026

Reviewed the current deployed design using PR #27's retained desktop and mobile
browser captures and the pinned Checklist Design landing page, tabs,
accordion, spacing/grid and accessibility checklists. Preserve the established
hero, brand, real product evidence and primary installation action.

Three narrow changes: a native compact navigation disclosure restores links
at tablet and mobile widths; the benchmark heading explicitly describes the
experiment rather than implying established results; stacked semantic and
benchmark illustrations use readable relation labels in place of orphaned
horizontal connectors. Desktop animation layouts and clocks are untouched.

Existing raw evidence, release labels, canonical story and generated Stageshow
bundle are unchanged. Source-level checks passed on the local prototype.
This environment blocked both localhost and file URL navigation in Chromium,
so fresh candidate visual and browser validation has not completed. The
existing browser suite now checks navigation availability, target size,
keyboard dismissal, viewport geometry and compact diagram states.
Do not claim the new page has passed rendered review before the checks run.

## v0.2.0 release refresh

The release tag dc6df450f44b9146f0156563bd658c69ab4be5d4 publishes the four supported binary archives, SBOMs, checksums and provenance. Keep historical v0.1.0 recordings unchanged. Present released semantic awareness, baseline-aware checks, LangSpan Live and one-command setup. The K1 comparison has three families; its LangSpan condition uses linked worktrees and one local coordinator. Neither the pilots nor dry runs establish comparative effectiveness. The newest fixture hardening and hookless check-write command are on main only.

The new demo asset is assembled using exactly the v0.2.0 dashboard page, built-in demo-scenes file and official SVG lockups according to dashboard.rs. The release verification job compares those bytes against the actual published binary's response, runs the real demo renderer, and saves captures. The iframe is sandboxed and the demo never polls the coordinator; its data is fictional and labeled. Actual v0.1.0 hook evidence remains separately available.

## Live release metadata

The permanent release CTA follows `/releases/latest`. An unauthenticated, bounded request to the public GitHub API updates the displayed tag and the complete platform/checksum link set, with a validated stable SemVer tag and uploaded assets. No token, new server, duplicate archives or cross-repository workflow is required. The static HTML retains the last reviewed v0.2.0 downloads, including matching checksums, for offline, rate-limited and no-JavaScript visits. Do not replace versioned evidence or product feature claims automatically. Browser regression tests simulate a new stable release, invalid/incomplete releases and rate limits.

## Product-first homepage

The approved shorter preview becomes the main page: inspect a local refusal, read the exact agent messages, try a signature change, explore the released dashboard, and install. The original full technical walkthrough and Stageshow bundle remain unchanged in substance; old technical hashes route to technical.html. The screenshot is the published v0.2.0 binary's labeled simulated demo, with its hash recorded in the media manifest. The website README is a public pointer; maintenance guidance is in docs/website-maintenance.md. No product performance results or unpublished installer claims.

## First-run and inspector refinement

The approved product-first layout remains. The original two recorded messages move into a single selectable hero disclosure, with byte-identical source text and a no-JavaScript fallback. The existing signature example adds the documented v0.2.0 linked-worktree rename notice, explicitly illustrative. The platform downloads and combined binary-install/setup command are visible immediately after the hero; verification remains linked, not omitted. Research and benchmark details stay in technical.html. No unpublished installer or comparative efficacy claim. Browser tests check the new inspector selection, original hashes, both semantic examples and direct release links; retain existing technical checks.

## Trust fixes and social card — 26 November 2026

Section E and C4 of the site review. What changed:

- Hosts. Every page names the same four hosts: Claude Code, Codex, Cursor and
  Antigravity. `technical.html#hosts` holds the evidence level for each, and
  the home page links to it. Gemini CLI no longer appears in public copy.
- Proof chips. One chip style with three words: **Recorded** (verbatim text
  from a real session, linked to its evidence file), **Simulated** (LangSpan
  Live's built-in demo data) and **Illustration** (authored, not a run).
  `assets/proof.css` owns the style. The home page hero switches between
  Recorded and Illustration with its step.
- Social card. `assets/product/social-card.png` is 1280×640 and shows the
  tagline, the recorded refusal line and the lockup, with no version number.
  `og:image` and `twitter:image` both name it.
- Versions. Version text on a page is marked `data-release-version` or
  `data-release-number`, so `assets/latest-release.js` keeps it current.
- Anchors. Markdown links to `langspan.dev/#…` sections that live on the
  technical guide now point to `technical.html#…`.
- Wording. "Local by default" replaces "Local-first"; dates read
  25 November 2026; the benchmark heading says "No published result yet";
  visible copy no longer names the animation kit.
- Legibility. No visible text is smaller than 11 px at 390 or 1440 px. The
  phone menu stays on screen at 358 px.

`review/link-check.mjs` checks anchors, version text, hosts and the card's
declared size, with no dependencies. The launch review workflow runs it.

Checks run on this revision, locally with Playwright 1.65.1 and Chromium:
`node review/link-check.mjs`, `node review/site-check.mjs` (all passes),
`node review/check-parallel-story.mjs`, `node review/semantic-git-example.mjs`,
`sh tools/assemble-site.sh`, `node marketing/scripts/social-card.mjs`, and a
render of `index.html` and `technical.html` at 390 and 1440 px in light and
dark color schemes: no horizontal scroll, no console errors, no text under
11 px and no unresolved in-page anchor.

## Layered home page — 26 November 2026

Sections A, B, C1 to C3 of the site review, with the owner's decisions 1 to 9.

- Order: hero, the problem, what each agent sees, get started, LangSpan Live,
  what runs where and what's verified, questions, go deeper. Get started comes
  before LangSpan Live. The page stops at eight sections and hands off to
  `technical.html` by name.
- Hero: the tagline is the H1. A facts row (runs on your machine, no account,
  Apache-2.0, version and platforms) and the four hosts sit under the
  buttons. Until an install script exists, the hero shows the button and no
  command.
- Hero loop: HTML, CSS and JavaScript. `assets/product-first.js` holds an
  equal copy of `marketing/motion/hero-loop/timing.json` and draws every frame
  from one `renderAt(t)`. It plays three 10-second loops, then holds on the
  recorded refusal with Replay. The step buttons seek and pause; reduced
  motion and `?motion=static` show the refusal frame; without JavaScript the
  refusal frame is the markup's default. `window.LangSpanHero` exposes
  `element`, `timing` and `renderAt` for the phone cut.
- Under 480 px the message card leads the loop, three dots replace the step
  tabs, and the interface example stacks with 13 px code. Under 600 px the
  dashboard shows two 1:1 crops of the v0.2.0 capture (the counts and the
  Refused edits block) instead of the shrunken screenshot.
- Questions: six collapsed answers that state the limits once. The evidence
  section shows "Local by default" and the host table.

Checks run on this revision, locally with Playwright 1.65.1 and Chromium:
`node review/link-check.mjs`, `node review/site-check.mjs` (release links,
the home page at five widths in light and dark, the technical page), and a
render of `index.html` and `technical.html` at 390 and 1440 px in light and
dark: no horizontal scroll, no console errors, no text under 11 px, no
unresolved anchor. At 390 × 844 the hero panel is 370 px tall and the recorded
refusal line starts at y = 636. The hero's `timing.events`, `easing` and
`holds_s` equal those in the timing file from pull request #35. Not checked:
playback on a real phone, and the phone cut's own render and freeze checks.

## Home page, revision 2 — 27 November 2026

Implements the owner-approved wireframe for langspan.github.io#39 and fixes
#40, with the owner's later direction on tone: no hedging in body copy, every
limit stated once in the questions, no placeholders and no dates on the page.

- Sections: hero, thesis and stages, what Git doesn't see (four scenes and
  Try it), how it works, across computers, works with, get started, open
  source, questions, for agents, closing.
- The proof section stays in `index.html` inside a comment until the
  benchmark publishes real numbers (LangSpan.dev #495, results from #172).
  The scenes that have no real recording (heard a change, rename held,
  checked before merging) are left out.
- Hero: LangSpan Live's "Now" view flows right to left over a recorded
  slice of LangSpan's own agents: two Claude Code sessions in one checkout
  and one in its own worktree, the only sessions with tool calls in the
  log for that stretch. There is no caption, label or date; the real
  repository, branch and file paths show that it is a real session (owner
  decision, 27 November 2026, recorded in the motion standard).
- The slice is `assets/evidence/hero-slice.json`: seq 28549 to 29303,
  19:52:00 to 19:58:00 local time (UTC−6) on 25 November 2026, which is
  01:52 to 01:58 UTC on 26 November. `marketing/scripts/export-hero-slice.py`
  exports it read-only from the coordinator log. The view's top bar names
  the repository, `Langspan/LangSpan.dev`, with no branch: the two
  shared-checkout sessions worked on a dogfood branch, and each lane's
  detail still names its real branch (LangSpan.dev#876). A re-export from a
  newer stretch of the shared checkout on `trunk` was searched for and not
  taken: the closest one, seq 301645 to 301912 on 27 November, has a rename,
  a signature notice and a held write, but the held write was retried before
  any reread and no message passed between the two sessions, which the
  Awareness stage shows. It keeps event types, seq
  numbers, times, tools, paths, line ranges, lane labels, the reason for a
  held write and the lane whose change held it, and which lane a message went
  to and which sent message an acknowledgement answers. It drops prompts,
  message text, digests, every ID, symbol names, workspace roots, home paths
  and other sessions.
- `marketing/scripts/build-hero-timeline.py` turns the slice and
  `marketing/motion/hero-loop/pacing.json` into `timing.json` (43 cards,
  three held writes, each re-read and saved, and two messages, in a 33.4 s
  loop) and writes the equal copy into `assets/product-first.js`, the lane
  names and a still for pages without JavaScript. Edits of one file by one
  agent less than 20 s apart become one card with a count. Idle time is
  compressed (each gap plays as 0.35 to 0.45 s); the order never changes.
  The flow stops for each coordination moment: 3.2 s for a held write, 1.0 s
  for a save turning green and 1.0 s for a message. The longest stretch
  between moments is 12.5 s, across the seam included. The flow speed,
  about 92 px/s at 1440 px, is an owner decision (27 November 2026).
- A held write's stop frames both of its cards: after the held card enters
  (200 ms), the camera eases out and pans together over 600 ms
  (`cubic-bezier(0.16, 1, 0.3, 1)`) to fit both with 48 px of margin, the
  wire draws card to card in 600 ms, the 150 ms emphasis plays, the view
  holds 1 s and eases back over 600 ms. The camera never scales card text
  below 10 px at wide sizes (12 px on phones). When both cards can't fit,
  the wire starts from the source lane's nearest card in view, marked
  "earlier"; on phones, or without such a card, a small chip beside the held
  card names the earlier change ("Held · #29 edited hook.rs earlier"). No
  wire starts from a bare lane edge.
- Each lane reads as the agent's chain of work: a 2 px line in the lane's
  color joins each card to that agent's next card, with 6 px nodes at the
  card edges. A gap of more than 30 s in the log is drawn dashed and
  lighter. A hollow dot where each lane's line leaves the lane names marks
  the lane's start. Held and message wires stay curves in their own colors,
  with labels.
- Cards use style B (owner's choice, 27 November 2026): a 14 px tool glyph
  per verb (edit, read, command, save, hold, message) tinted in the lane's
  color, monospace path pills, 12 px text, and coral only on held writes.
- Held and message wires run through the gap between the two lanes and
  enter each card through its top or bottom edge, never across a card. Only
  the current moment's wire is at full strength; earlier wires fade to
  25 percent within 400 ms after their stop. Labels, markers and chips stay
  fully inside the canvas.
- Final touches (owner, 27 November 2026): the pinned lane names sit behind
  a solid edge with a 1 px divider (no gradient), the Held wire is a crisp
  2 px coral stroke (no glow), and cards have no colored left border; lane
  color shows in the chain nodes and the glyph tint.
- The canvas flows continuously and loops without a seam: the loop's last
  cards are followed by the next loop's first cards, one loop's width
  further on. Cards keep their order in time across lanes and are pushed
  right only to clear the card before them in their own lane. Cards, wires
  and labels are drawn from pools as they enter the view, so the page keeps
  at most a few dozen card elements.
- Interaction: Pause or Play, zoom in, zoom out, Fit (the whole loop),
  Follow newest; Ctrl or pinch wheel and pinch zoom; drag pans; arrows, + and
  -, 0 and L on the focused canvas. Zoomed out, cards lose their last line,
  then become lane-colored blocks; their details stay one click away. A
  click on a card, a wire label or a lane name opens a small details
  popover. Any interaction pauses the flow; it resumes after 8 s, or at once
  on Play or Follow newest. Reduced motion shows the first held moment,
  paused and interactive.
- #40: the version shows the latest release (v0.8.0 until
  `assets/latest-release.js` reads a newer one), and the host table and the
  technical guide's host states match the product README.
- The phone-cut check treats any small move like a feedback change: when no
  frame-to-frame change reaches the freeze detector's floor, a declared hold
  may run through it, and the move must still change the decoded pixels. It
  also checks that every beat starts within 50 ms of its time in the timing
  file, and the renderer writes stills at 1, 4, 4.8, 6, 7.5 and 10 s.

## v0.16.0 refresh (LangSpan.dev #767)

The home page gains a twelfth section, `#one-checkout`, after how it works.
It covers what v0.16.0 makes the default: many agents in one checkout,
`langspan commit --mine`, `langspan land` under the repository's checks,
and stop the line. Each item carries its evidence level from the core
repository: `commit --mine` ran on a real Codex 0.171.0 session
(`docs/evidence/codex-real-host`, run 6a); landing and stop the line are
tested with real Git and a real coordinator (`tests/land_gate.rs`,
`tests/stop_the_line.rs`) and have no run by a real agent yet.

The figure is the Value view's delivery performance row, cropped 1:1 from
the core repository's retained `docs/evidence/value-page` screenshots at
390 px (light and dark; provenance in `marketing/published-assets.json`).
It is shown at its own size on every width, so its text stays at the size
the dashboard drew it. The crop holds no date, as the home page rule asks.

Other changes: the open-source band links the protocol specification
(version 1; no coordinator implements all of it yet, the reference
included) and the release notes; the questions name C among the languages
with interface notices and describe worktrees as optional; the agent rules
name `commit --mine` and `land`; the version shown before
`assets/latest-release.js` answers is v0.15.1, the latest published release
with all four archives and `SHA256SUMS`. v0.16.0 is still a draft with no
assets, so the script shows it once it is published.

Checks run locally on macOS: `node review/link-check.mjs`,
`sh tools/assemble-site.sh`, and `node review/site-check.mjs` (which runs
`review/product-first-check.mjs` and the release fallback checks) against
`python3 -m http.server`; all passed. The new section was inspected at
1440 px and 390 px in light and dark.

## v0.16.1: scenes from the Live view, the K1 proof and the visual review (LangSpan.dev #767)

The home page now teaches one picture. The three numbered scenes in "Git
understands which files changed" and the three steps in "How it works" are
stills of the hero's own Live view. `marketing/scripts/build-hero-timeline.py`
writes them between `BEGIN SCENE` markers from cards of the same recorded
slice, named by seq in its `SCENES` table: a held write, its re-read and save
(seq 28617, 29204, 29230, 29243); two edits to different lines of one file
(29075, 29128); a message and its delivery 14 s later (29178, 29196); and
single cards for the three steps (28551, 29224, 28584). Time runs left to
right as in the hero; on a phone each lane stacks. The hand-drawn mini cards
are gone, so no scene shows data the log doesn't hold.
`review/product-first-check.mjs` checks that every scene card cites the seq
numbers of a hero card and keeps its verb.

The mechanism is one inline SVG (vertical, so its 14 px labels stay readable
at 390 px), with every arrow labeled. The proof section is back, after how it
works: the K1 `private_decision` result as a table drawn as a chart, five
squares per setup for the trials whose combined build passed before repair,
and bars for tokens per trial. The caption states the cost (1.25 to 1.54
times the tokens of shared task descriptions) and the limits, and the
section links the evidence and every trial. The check compares the six rows
with the published evidence. The question "Is there a measured result?" now
answers from it.

Copy: one hero paragraph instead of two; the hero facts line has no middle
dots; the page title has no dash. The guide pages show v0.16.1 output: the
setup plan lists the three skills it adds, and the reference drops the
`conformance` commands and Ruby, which v0.16.1 doesn't have. The version
shown before `assets/latest-release.js` answers is v0.16.1.

Visual design review: CI's Chrome couldn't start its sandbox on Ubuntu 24.04,
so neither audit rendered a page and the job failed on every branch. The job
now allows unprivileged user namespaces first. Findings fixed here: colour
literals in `product-first.css` moved into tokens; `overflow-x: clip` on
`html` and `body` instead of `hidden`; the held card's label is sentence
case, untracked; the camera buttons don't wrap; a hero card's keyboard focus ring is drawn inside the card, because the card clips anything outside it and the ring wasn't visible. Findings not adopted: the
Hallmark stamp comment; the eyebrow over the H1 (approved design); the 450-word
page limit and one-idea-per-screen rule; lane labels with a middle dot and
line ranges with an en dash (both are data from the recording); hero cards
passing under the pinned lane names (the hero's design); the 4 px spacing
reflexes.

Checks run locally on macOS with the pinned Playwright 1.65.1 Chromium:
`node review/link-check.mjs`, `node review/site-check.mjs` (with
`review/product-first-check.mjs`), `node review/check-parallel-story.mjs`,
`node review/semantic-git-example.mjs` and `sh tools/assemble-site.sh`; all
passed. Hallmark and Taste Skill ran at their pinned commits; their results
are in the pull request. The changed sections were inspected at 1440 px and
390 px, light and dark.

## Story v2: run agents in parallel, ship together (#44)

The home page now sells delivery, not only awareness, following the owner's
story v2 (29 November 2026): "Run agents in parallel. Ship together." Ten
sections: the hero (the same Live timeline), the problem (three cards with a
small diagram each), how it works (four numbered stages: awareness and
coordination as scenes from the hero's log, integration and delivery as inline
SVG flows with a vertical version for phones), many agents in one checkout (a
side-by-side SVG), the dashboard (captures of the Live, Value and Moments views
from a real run on the owner's Mac), proof (K1, with the arms named as the
evidence runs them: separate clones, shared task descriptions, LangSpan in
worktrees), the host table, get started, questions, and the closing with the
footer. Removed: what Git doesn't tell your agents (its held and message scenes
moved into the stages), across computers, open source and for agents. The
build script's `SCENES` table keeps only `held` and `message`.

The story's eyebrow over the H1 and the middle dots in the hero's facts line
are not used: Hallmark rules 54 and 63 fail them. The category line stays in
the page title and the footer, and the facts are a list with hairlines. Two-part
"X. Y." headings are limited to the H1 (Taste copy-lint budget). No Homebrew or
npm line: LangSpan.dev's `docs/concepts/limits.md` says no formula is
published, and `npm view langspan` returns 404.

Visual design review: every rule now passes, with no rule disabled or
weakened. The fixes: each section after the hero is exactly one or two screens
at 1440x900 and holds one heading; the hero is one screen; no caption under a
visual; every section and card carries a visual; one split line (five columns
of text, seven of visual) on every split; the header, sections and footer on
the container lines; the hero's lane names on two lines with no middle dot,
and its cards' words fading before they reach the pinned names or the frame's
edge; one button style and 44 px controls; colour literals in `proof.css`
moved into tokens; the Hallmark stamp on line 1 of `product-first.css`; the 4
px spacing scale; `:active` and `:disabled` states; and headings that name a
part of the product.

Checks run locally on macOS with the pinned Playwright 1.65.1 Chromium and the
pinned Hallmark and Taste Skill commits, exactly as
`.github/workflows/visual-design-review.yml` runs them: Hallmark exit 0 (0
FAIL), Taste copy-lint exit 0, Taste consistency exit 0 (0 FAIL at 1440 and
390), `review/visual-rehearsal.mjs` exit 0. Also `node review/link-check.mjs`,
`node review/check-parallel-story.mjs`, `node review/semantic-git-example.mjs`,
`node review/site-check.mjs` (with `review/product-first-check.mjs`) and
`sh tools/assemble-site.sh`: all passed. The page was inspected at 1440 px and
390 px, light and dark.

### Polish before review (#44)

- Awareness, stage 01: its scene shows one agent's message reaching another
  with its next prompt, so the copy now says exactly that and links to how
  messages work. The slice keeps a briefing's type and time but not what it
  said, so a scene can't show an interface notice without a new export.
- Dashboard: the Value view is a larger real capture (LangSpan's own releases
  and the changes waiting on `trunk`, from langspan 0.18.2), beside the Value
  and Moments text. The text names the repository the capture reads, and
  `AGENTS.md` now says a dashboard capture whose view doesn't name its
  repository needs that; a Recorded chip isn't used, because the home page
  carries no "recorded" wording (`review/product-first-check.mjs`). Provenance
  is in `assets/evidence/dashboard-captures.md`.
- Dashboard, Live: a fuller real frame (two agents, 12 cards) replaces the one
  whose lanes were mostly empty. No write was held in the half hour the view
  was watched, and the Live view names a lane by its branch, so agents in one
  checkout show as `trunk` and `trunk (2)`. A cropped version left the
  section's first screen short enough to fail Taste's section-gaps rule; the
  whole frame passes.
- Install: `brew install langspan/tap/langspan` and `npm install -g langspan`
  sit in a disclosure under the install script, both checked on macOS arm64
  (29 November 2026: each installed langspan 0.18.2). Open, they would put the
  get-started screen over Hallmark's 95-word budget (104 words).
- Social card: the tagline is "Run agents in parallel. Ship together."; the
  card is rendered again by `marketing/scripts/social-card.mjs`, and its hash
  in `marketing/published-assets.json` and the image's alt text follow.

Checks run locally on macOS with the pinned Playwright 1.65.1 Chromium, and
Hallmark and Taste Skill at their pinned commits as
`.github/workflows/visual-design-review.yml` runs them: Hallmark exit 0 (0
FAIL), Taste copy-lint exit 0, Taste consistency exit 0 (0 FAIL at 1440 and
390), `review/visual-rehearsal.mjs` exit 0, `node review/link-check.mjs`,
`node review/site-check.mjs`, `node review/product-first-check.mjs`,
`node review/check-parallel-story.mjs`, `node marketing/scripts/social-card.mjs`
and `sh tools/assemble-site.sh`: all passed. The changed sections were
inspected at 1440 px and 390 px, light and dark.

## Header fit just above the mobile menu — 29 November 2026

Between 761 px and 785 px wide the full header (brand, four links, version
tag and Install LangSpan) needs about 786 px, so the Install button ran up to
24 px past the content edge. Up to 819 px the version tag now hides and the
button keeps its place at the right edge, as it does with the mobile menu,
which also has no version tag. The 819 px bound leaves room for a longer
version tag. Every other width looks as before.

A headless Chromium sweep from 360 px to 1600 px in 8 px steps, plus 761 px
and the even widths from 762 px to 776 px, compared each header element's box with the
header's and the header's `scrollWidth` with its `clientWidth`, in light and
dark: no overflow at any width (before the change: 761 px to 784 px
overflowed). Checks run locally on macOS with the pinned Playwright 1.65.1
Chromium: Hallmark exit 0 (0 FAIL), Taste copy-lint exit 0, Taste consistency
exit 0, `review/visual-rehearsal.mjs` exit 0, `node review/link-check.mjs`,
`node review/site-check.mjs`, `node review/product-first-check.mjs`,
`node review/check-parallel-story.mjs`, `node review/semantic-git-example.mjs`,
the Stageshow rebuild with no diff and `sh tools/assemble-site.sh`: all
passed. The header was inspected at 390 px, 768 px and 1024 px, light and
dark.

## Install first: Homebrew, npm and the npx demo (LangSpan.dev#858) — 29 November 2026

The home page now leads with the package managers. npm's `latest` is 0.21.0
and the Homebrew formula is on v0.21.0, so the earlier note that no formula or
npm package is published no longer holds.

- Hero: the eyebrow-free H1, the sub and the live animation are unchanged
  (`window.LangSpanHero` and its script untouched). An install switcher
  (Homebrew, npm, Shell; Homebrew selected) sits at the foot of the hero's
  text column, directly above the animation. It is an ARIA tab list with
  arrow keys, Home and End and one tab stop; its copy buttons are the page's
  `data-copy` buttons. Without JavaScript the tabs stay hidden and all three
  commands show. With JavaScript the three panes share one grid cell, so a
  switch never changes the hero's height. The buttons are View on GitHub and
  Try the demo, and the facts read Local-first, macOS and Linux, No account
  required. To keep the animation's position, the buttons and facts share a
  line from 1248 px up; from 1280 px the canvas sits exactly where it did.
- A new section, `#try-demo` (the old `#demo` anchor still redirects to the
  technical guide), after how it works: `npx langspan demo` beside its output.
  The output is a real run of `npx -y langspan@latest demo` (langspan 0.21.0)
  in an empty folder, exit 0; the raw capture is
  `assets/evidence/demo-output-v0.21.0.txt`. On the page only the temporary
  folder's suffix and the admission ID are shortened to "…"; no line was added,
  removed or reworded, and the `$ npx langspan demo` prompt line is the
  command that was run. The text beside it names the version.
- Get started and the closing section list the installs in one order:
  Homebrew, npm, the npx demo ("Try it first"), the install script, then
  GitHub releases for a manual install and checksum verification. Nothing sits
  in a disclosure. To stay under Hallmark's 95-word screen budget, get started
  has three steps (the demo has its own section) and its platform line moved
  under the commands.
- `review/product-first-check.mjs` checks the new section order, both install
  orders and copy buttons, the switcher's keys, its constant height and its
  place above the animation, and the no-JavaScript fallback. The drop of the
  closed-disclosure assertion follows the issue's acceptance (no expander).

## Every product visual shows a change of state (LangSpan.dev#861, #862) — 30 November 2026

Below the hero, each visual that moves now replays its evidence, one step at a
time. One clock drives them all: `marketing/motion/scenes/timing.json` (step s
enters at s × beat with the entrance curve over 280 ms and 8 px; the replay
holds, then every step leaves together over 160 ms with the exit curve, so the
last frame flows into the empty first one). `marketing/scripts/build-scenes.py`
writes the clock onto each `[data-replay]` element, and the hero is unchanged.

| Section | What plays | Evidence |
| --- | --- | --- |
| Problem | the three diagrams, step by step, one shared control | diagrams |
| 01 Awareness, 02 Coordination | the slice scenes, card by card | `hero-slice.json`, seqs on each card |
| 03 Integration | `langspan land`: a pass, a failing gate that pushes nothing, then a pass after a fix | `land-gate-v0.21.0.json`, Simulated: langspan 0.21.0, two example sessions, no agent |
| 04 Delivery | #833, #849 and #859 merged from trunk to main; v0.20.0 and v0.21.0 released; #859 waiting | `delivery-v0.21.0.json`, from GitHub |
| Demo | the recorded `npx langspan demo` output, line by line | `demo-output-v0.21.0.txt` |
| One checkout | both diagrams, step by step | diagrams |
| Dashboard | Live: a six-minute time-lapse film of the real view; Moments: scenes 73 to 78 of 178; Value: just before and just after v0.21.0 | `dashboard-captures.md`, `delivery-v0.21.0.json` |
| Proof | the K1 trials fill in once, then stay still | K1 evidence |

The closing section is one call to action (LangSpan.dev#861): "Run agents in
parallel. Ship together.", "Open source. Your agents. Your repository.", Get
started and View on GitHub, with no install commands, beside a Live view still
of a held commit (`live-held-write.webp`, see `dashboard-captures.md`), which
appears nowhere else on the page. The problem heading reads "Starting agents is easy, but shipping their
work together is hard."

Checks run on this revision:

- `review/site-check.mjs`: PASS, including the new `review/scene-replay-check.mjs`
  (clock equal to timing.json for 13 replays; cards match their evidence;
  reduced motion and no JavaScript show every step; a replay off screen stays
  at 0 s and plays once on screen; Pause stops the clock and Play resumes it;
  K1 stops at its last frame; four seeks per replay redraw identical pixels;
  the loop's last frame is empty; the film loads and plays only on screen and
  pauses off screen) and the home-page check (slice scenes cite the slice;
  the closing section repeats no install command).
- `review/link-check.mjs`: PASS. `review/visual-rehearsal.mjs`: no findings.
- Hallmark sloplint: 0 FAIL, 18 WARN. Taste copy lint: 0 FAIL. Taste
  consistency at 1440 and 390: 0 FAIL, 41 WARN.
- The Live film decodes at 1600×798, 30 fps, 1154 frames (180 captures at 5
  per second, then a 3-second hold of the last frame, which is the poster); it plays once
  per visit to the screen and holds its last frame, so it has no loop seam.

## Motion polish: connectors that meet their shapes, one entrance vocabulary (LangSpan.dev#876) — 30 November 2026

The owner's review found the scene ideas right and the execution janky:
lines that stop short of the boxes they join, crosses and arrowheads off
their lines, and elements that pop in. This pass changes no content and no
replay data.

What was wrong, per scene, and the fix:

- **Problem cards (overlap, combined, waiting).** Links stopped 4 units short
  of both boxes, and the cross sat beside the join of the two links rather
  than on it. `build-scenes.py` now draws the three diagrams from one table
  of boxes: every link starts and ends on the outer edge of a box's stroke,
  the two links join and run on as one line, and the cross is centred on that
  shared line. Labels are centred on their boxes with `dominant-baseline`.
- **One checkout (worktrees, checkout).** Arrows started 4 units below their
  boxes and ended 6 above the next one, the boxes at x = 0 and 268 lost half
  their stroke to the viewBox edge, and the arrows to Merge and Commit
  appeared before the box they point at. The diagrams are now drawn from the
  same table: an arrow's line ends inside its head and the head's point
  touches the target's edge; the viewBox leaves one unit round the boxes; an
  arrow and the box it leads to share a step.
- **Awareness and Coordination (message, held).** The Held and Message wire
  was a 12 px tick over a pill, joined to neither card. `build-hero-timeline.py`
  now spans the wire from the column of the card above to the column of the
  card below, and the CSS draws it down from the first card's bottom edge,
  across through the pill, and into the second card's top edge, on whole
  pixels; on a phone it is one vertical line between the lanes.
- **K1 chart.** Row labels and results sat about a pixel off the centre line
  of their squares; `build-scenes.py` now centres them on it.
- **Every replay.** Travel was written to two decimals, so text moved by
  fractions of a pixel. Moments and Value slid a full screenshot 8 px over
  the one under it.

One motion vocabulary, written in `marketing/motion/scenes/timing.json` and
`assets/product-first.js`: a shape enters with opacity and 8 px of travel
(280 ms, entrance curve), snapped to whole pixels in HTML and half units in
SVG; a connector never travels, it draws along its length and its head fades
in 112 ms later; shapes that a connector leads to start 112 ms after it (40
percent of an entrance), and several shapes in one step follow 60 ms apart;
a picture that replaces the one under it and a line of terminal output only
fade. Beats, holds and the 160 ms exit are unchanged.

Checks run on this revision:

- Frame scan: every replay sought every 100 ms over its whole loop at 1440
  and 390, light and dark (52 runs): the replay's box never changes size,
  every travel value is snapped, and no inline style is left at rest. The
  same scan on `main` found unsnapped travel in all 52 runs.
- Before and after frame strips at 100 ms for the combined, held and checkout
  scenes; a clip of each replay rendered frame by frame from `renderAt(t)` at
  30 fps; a recording of the home page scrolling with the scenes playing.
- `review/site-check.mjs` (with the replay check: seek parity, loop seam,
  reduced motion, visible-only playback, Pause and no-JS) and
  `review/link-check.mjs` pass; axe finds no violations at five widths.
- Hallmark sloplint: 0 FAIL, 18 WARN. Taste copy lint: 0 FAIL. Taste
  consistency at 1440 and 390: 0 FAIL, 47 WARN. Visual rehearsal passes.

## Homepage delivery evidence and first-run film (December 2, 2026)

The hero keeps the real three-session replay. A separate release link points
to [the 38-change promotion](https://github.com/Langspan/LangSpan.dev/pull/1029)
and [v0.33.0](https://github.com/Langspan/LangSpan.dev/releases/tag/v0.33.0).
The delivery scene draws its three batches from
[`delivery-v0.35.0.json`](../assets/evidence/delivery-v0.35.0.json).
The older dashboard captures retain the v0.21.0 data they show. The proof
section distinguishes notice timing from the four-arm ten-agent build comparison.

The setup film records the Linux first-run flow from
[the filmed revision](https://github.com/Langspan/LangSpan.dev/commit/e5ce56cd8d102d5ad34b36d34a1bc07a4e1c82fc).
The terminal used a test home. The native player starts on request, has a
poster from the first question, and supports captions and full screen. The
nearby text walkthrough also works without JavaScript. Both encodings are
silent, 1488 × 670 at 25 fps for 578 frames (23.12 seconds).
Caption timings (in `onboarding.en.vtt`, removed on 16 December 2026) followed the recording,
including the unchecked hook and MCP checks and the final dashboard HTTP
response. The caption links to the setup instructions for the released CLI.

Checks run for this revision included public-site assembly, link validation,
the semantic Git example, scene regeneration, and playback of the full WebM in
the desktop browser. The original demo bookmark now opens the setup section.

## What passed and what shipped (December 2, 2026)

The hero now pairs the three install choices with an example of a published
batch. The setup film plays muted when it enters view. Scroll away to pause,
or use the player’s Pause control to keep it paused. At the end the dashboard
poster shows LangSpan's own repository, with controls to explore the dashboard
or replay setup. These are two captures. The filmed first-run session ends at
the local dashboard's HTTP response. The dashboard section follows immediately.

The ten-agent comparison reports checks run on code fetched from the test
repository’s local `main`. The four-arm table includes token costs and links
to the original [trial rows](https://github.com/Langspan/LangSpan.dev/blob/v0.37.0/docs/evidence/k1-shared-checkout-n10/results.md)
and [grading code](https://github.com/Langspan/LangSpan.dev/blob/7a7a57da9cd5355f417e7c9781c5eb6b0a5ea299/benchmarks/coordination/oracle.py#L354-L375).
The plain shared checkout and the LangSpan shared checkout both passed every
trial of the private interface-change task. The separate delivery example
links the [sender identity incident](https://github.com/Langspan/LangSpan.dev/issues/1013)
to [four successful promotion workflows](https://github.com/Langspan/LangSpan.dev/pull/1034/checks),
the merged batch, the published release and the [installation checks](https://github.com/Langspan/LangSpan.dev/actions/runs/46818709798).

Verification included assembling the public files, checking local links
and the shared Git example, regenerating the scenes byte-for-byte, and
watching the onboarding film autoplay through to the credited dashboard
poster in a desktop browser.

## Homepage copy and captions (December 2, 2026)

The setup film credits Codex on Linux. When it ends, the credit changes to
LangSpan's own repository with the dashboard image. The landing example
identifies its two scripted sessions beside the gate output. Each workflow
example has one heading, and the supported-agent table links to the behavior
observed for each host. Readers can still inspect the local benchmark's
acceptance criteria and the separate published release.

The pinned Taste copy check counted 1,363 words, down from 1,484. Its only
warning concerned the benchmark table, which provides the four comparable
results and their token costs. Hallmark's source scan reported zero failures.
Site assembly, link checks, the semantic Git example and deterministic scene
regeneration passed.

## Homepage and share card, 2 December 2026

The homepage now opens with “Split the work across agents. Ship it in one
piece.” The examples follow a feature through a stale edit, a test on the
combined changes, and a release. The FAQ explains how a single Claude Code
session and its subagents share commit ownership.

The 1280 × 640 share image uses the same headline and the receipt from
[PR #1034](https://github.com/Langspan/LangSpan.dev/pull/1034). The batch
merged 11 changes to main and passed four GitHub workflows. Its image URL
includes the first eight characters of the PNG’s SHA-256 so shared links can
pick up the new artwork.

At 1440 and 390 pixels, the headline wraps at the sentence boundary and the
install selector shows the correct command for each method. The onboarding
film plays muted in view and keeps its poster in static-motion mode. Two
renders of the card produced the same PNG. Site assembly, link and share
metadata checks, the semantic Git example, and the story consistency check
passed. The source design and copy audits reported zero failures. The copy
audit still flags the benchmark table, which preserves the trial results
and their token costs.

On shorter laptop windows the hero grows to fit its timeline. At 1280 × 720
users can scroll to all of the activity cards. At 1440 × 1100 the hero
still fits one screen. The browser check now verifies that the timeline
fits within the hero and starts its drag from visible status text.

## README v2 copy and recordings (16 December 2026)

The homepage, protocol page and guide follow the owner-approved README v2
copy. The hero uses the new tagline, “Put several coding agents on one
feature. Get one working change.”, which replaces the earlier category, “the
shipping layer for AI coding agents”. The hero line under the install
switcher links the private-decision study: 5 of 5 combined builds passed with
LangSpan, 0 of 5 with separate clones. The problem section is now Without
LangSpan and With LangSpan. The host table and diagram list Claude Code,
Codex, Grok Build and Antigravity. Get started shows three ways in: the
`langspan` screen, your own Claude Code or Codex session, and headless JSON.
`protocol.html` presents WCP as the open protocol under LangSpan and links
`docs/wcp.md` and `spec/wcp/v0.1` on LangSpan.dev `main`. No lead agent is
shown before 0.64.0.

The story and Claude Code status bar recordings come from the GIFs in
LangSpan.dev `docs/assets/recordings/` (story at `main` 5c7d441, status bar
at PR #1675's 4ed58b8). The motion standard doesn't allow a GIF on the site,
so each GIF was converted with ffmpeg into WebM (VP9) and MP4 (H.264) with
the same size, frame rate and frame count, and its last frame became a PNG
poster. Both use `controls muted playsinline preload="none"` and never
autoplay. The story recording is labeled Simulated: the real binary with
scripted stand-in agents.

Checks run: `node review/link-check.mjs` and `node review/site-check.mjs`
against `python3 -m http.server`, `sh tools/assemble-site.sh`, a tag-balance
parse of the edited pages, ffprobe frame counts, a Playwright playback check
of both videos (paused and unloaded until played, then playing WebM), and
screenshots of the changed sections at 1440 and 390 px with no horizontal
overflow or console errors. No phone or second reviewer has checked the
recordings yet.

## Hosts, tagline and social card (18 December 2026)

F06b items 1-3. Cursor and Hermes were already gone from `technical.html`,
`guide/concepts.html` and `guide/reference.html`. The `technical.html#hosts`
table now links each of the four hosts to its page in LangSpan.dev
`docs/hosts/`, including `grok-build.md`. `guide/concepts.html` links the same
four pages. `marketing/profile-copy.md` and `marketing/social-copy.md` use the
tagline "Put several coding agents on one feature. Get one working change."
in place of "the shipping layer for AI coding agents".

The social card headline is the new tagline. Only the `<h1>` and `<title>` of
`marketing/film/social-card.html` changed; the lockup, palette and PR #1034
receipt are as before. `node marketing/scripts/social-card.mjs` rendered it
at 1280x640 with Playwright 1.65.1 on macOS. Its hash in
`marketing/published-assets.json`, the `?v=` query and the alt text on the
four pages follow.

Checks run: `node review/link-check.mjs`, `node review/web-rules-check.mjs`,
`node review/release-links-check.mjs`, `sh tools/assemble-site.sh`, and,
against `python3 -m http.server`, `review/site-check.mjs`,
`review/guide-check.mjs`, `review/case-study-visual-check.mjs` and
`review/check-parallel-story.mjs`: all passed. The rendered card was
inspected by eye.

## Story recording on langspan 0.66.0 (19 December 2026)

The story recording is the 0.66.0 take: three agents start on "add dark
mode", claude-3 waits while claude-2 edits `src/theme.css`, `/why claude-3`
explains the wait, the change lands on main and claude-3 resumes; the footer
ends at "3 agents · 1 conflict prevented". `assets/product/story.webm` (VP9)
and `story.mp4` (H.264, `+faststart`) are encoded from the clip's MP4 at
1064x628, 25 fps, 509 frames, 20.36 s; the poster is the GIF's last frame.
The media kit in `marketing/media/story/` has the same clip. Captions,
`aria-label`s and the closing still's alt text describe the new clip.

Checks run: ffprobe size, frame count, duration, profile, pixel format and
audio of every export; the source-frame text scan for tokens, emails,
account IDs, home paths and bypass text; decoded frames of each MP4 and the
WebM inspected by eye, with padding sampled at `#171717`;
`node review/link-check.mjs`, `node review/web-rules-check.mjs`,
`sh tools/assemble-site.sh`, and `review/site-check.mjs` against
`python3 -m http.server`: all passed.
