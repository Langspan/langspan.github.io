# LangSpan website context

Read [docs/launch-readiness.md](docs/launch-readiness.md) and [website maintenance](docs/website-maintenance.md) for the product story, current claims,
implementation evidence, local preview and review process.
The current redesign's rationale, provenance and verification belong in
[docs/marketing-overhaul.md](docs/marketing-overhaul.md).

## Design workflow

Use Impeccable for page and UI work alongside LangSpan's brand voice.
Use the installed `impeccable-product-pages` guidance or an available
`impeccable` skill. If neither is available, read the
[pinned upstream skill](https://github.com/pbakaus/impeccable/blob/b49177d32788f2dc585c42831d845dacf1ebed2c/.agents/skills/impeccable/SKILL.md)
and the relevant playbook in its `reference/` directory.
Use existing project context when optional tooling cannot run.

Before any motion or media work (an animation, loop, film, still, video,
poster or README card), read the
[LangSpan motion standard](.agents/skills/langspan-motion/SKILL.md). Its
reference is the [motion playbook](docs/motion-playbook.md). Write the timing
before the motion, reuse the page's own components, and check decoded video
against the declared holds and the loop seam, not only stills.

Treat the marketing page as a Persuade surface: explain the coordination
problem, show a useful example and help visitors choose their next step.

For a substantial change, critique the section being changed, then refine
the relevant layout, typography, copy or interaction. Use audit and adapt
checks for accessibility, performance and screen sizes. Finish with polish
and inspect the rendered result at desktop and narrow sizes. Scale the
review to the change and report only checks actually performed.

## Brand and product basis

The maintenance guide's “Brand and product basis” section supplies the existing direction.
Use the [approved brand assets](assets/brand/README.md) without redrawing them.
Keep the warm-white, near-black, slate and coral identity.
The approved tagline is **Put several coding agents on one feature. Get one working change.** It replaced the earlier category, “the shipping layer for AI coding agents”, on 16 December 2026 (owner decision, README v2); don’t reuse the old category. LangSpan is the product people install; the open Workspace Coordination Protocol (WCP) is the engine underneath, and `protocol.html` presents it. The homepage offers three ways in: the `langspan` terminal screen, the Claude Code or Codex session you already run, and headless JSON for scripts. Name only the four supported hosts: Claude Code, Codex, Grok Build and Antigravity. Don’t show or claim a lead agent before LangSpan 0.64.0. Do not claim production deployments, faster customer delivery or financial ROI as measured outcomes. Keep the official logo and approved social card without replacing them.
Distinguish authored illustrations, observed behavior and outcomes
the product still needs to demonstrate.
Use the core repository's current mission, implementation status and retained
evidence for product claims. Its published binary availability and live-host verification are
different statements; local edit checks and remote awareness have different
scope. Older status notes do not override newer retained evidence.

The homepage (revision 2, langspan.github.io#39; story v2 in #44) has eleven sections: a hero ("Put several coding agents on one feature. Get one working change.", the README v2 lede, the 5 of 5 against 0 of 5 study result and an install switcher for Homebrew, npm and the script above the animation), Without LangSpan and With LangSpan (three cards, each with a small diagram drawn step by step, then four outcomes beside the story recording), how it works (four examples: messages, conflicting edits, the landing check and releases, each a replay: the first two from the hero's slice, integration from a Simulated `langspan land` run in `assets/evidence/land-gate-v0.21.0.json`, delivery from three published releases in `assets/evidence/delivery-v0.35.0.json`), the first-run setup recording (native video, captions and transcript; the old `#try-demo` bookmark points here), the dashboard (a Held → Passed → Shipped replay on the scene clock, from the recorded held commit and the frozen GitHub record of PR #1034 and v0.35.0, six consecutive Moments scenes, and the Value view just before and after v0.21.0), many agents in one checkout (a side-by-side SVG), proof (the interface-notice and shared-checkout trials, with the full ten-agent comparison one disclosure away), works with (the host table), get started (with the three ways in and the Claude Code status bar recording), questions, and a closing call to action (Get started and View on GitHub, no install commands, LangSpan.dev#861) with the footer. The install list in Get started keeps one order: Homebrew, npm, the install script, then GitHub releases (LangSpan.dev#858). Every section after the hero is one or two screens tall at 1440x900, as the visual design review requires. The scenes are stills of the hero's view: `build-hero-timeline.py` writes them between the `BEGIN SCENE` markers from cards of the same slice, named by seq in its `SCENES` table, so a scene can show only what the log holds. The hero is LangSpan Live's "Now" view flowing right to left over a recorded slice of LangSpan's own agents, `assets/evidence/hero-slice.json`, with no caption or date. `marketing/scripts/export-hero-slice.py` exports the slice read-only from a coordinator log and keeps only types, seq numbers, times, tools, paths, line ranges, lane labels and the links of holds and messages; `marketing/scripts/build-hero-timeline.py` turns it and `marketing/motion/hero-loop/pacing.json` into `timing.json`, the equal TIMING copy in `assets/product-first.js`, the lane names, the scenes and a still for pages without JavaScript. Lanes come from the fixture, so a recording with more agents needs no redesign. Every card and wire cites its seq numbers, and `review/product-first-check.mjs` checks them against the fixture. `assets/product-first.js` draws any frame with one `renderAt(t)` and exposes `window.LangSpanHero`. Apart from the native onboarding video, each motion scene below the hero uses a `[data-replay]` element (LangSpan.dev#862): its clock is `marketing/motion/scenes/timing.json`, `marketing/scripts/build-scenes.py` (run after `build-hero-timeline.py`) writes it and the land and delivery scenes into `index.html`, `assets/product-first.js` draws any frame with `window.LangSpanScenes.renderAt(name, t)`, and `review/scene-replay-check.mjs` checks the clock, the evidence, visible-only playback, Pause, seeks, the loop seam, reduced motion and no-JS. On the homepage, credit recordings in plain language and identify scripted examples beside their source. Keep state labels inside the product UI. The technical pages use `assets/proof.css` for evidence types. One exception (owner decision, 27 November 2026): a product view that replays a real recorded session needs no visible label when it shows the real repository, branch and file paths, and its fixture with provenance (seq range and date) is in this repository. A capture of a real dashboard view follows the same rule: when the view itself doesn't name its repository, the text beside it does (not a caption, which the visual design review refuses), and `assets/evidence/dashboard-captures.md` keeps its provenance. Simulated and illustrative visuals keep their labels. Keep placeholders and dates off the home page.

## Source and delivery

GitHub Pages serves static HTML, CSS and JavaScript; the whole site has no
build step. The Stageshow demonstration is a React island built separately
from `demo-src/` into the committed `assets/coordination-demo.js`. Read its
[guide](demo-src/README.md) before changing that component. Rebuild with
`npm ci --ignore-scripts` and `npm run build` inside `demo-src`, and keep its
source, generated asset and dependency provenance together.

The hero's `assets/shared-work-canvas.js` is original code informed by
living-canvas. Page transitions use the locally included Motion mini. Preserve
upstream licences and distinguish actual vendored components from design
guidance. Edit the source files identified in the maintenance guide.
Keep content readable without JavaScript, with keyboard controls and reduced motion.
Check visible playback and pause behavior as well as static screenshots.
Earlier validation documents describe earlier page versions; record the
checks actually run for this revision in `docs/marketing-overhaul.md`.
Use the existing preview and pull-request workflow.
A design refinement follows the established identity and requested scope.
