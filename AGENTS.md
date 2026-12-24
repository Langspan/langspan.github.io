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
The approved tagline is **Put several coding agents on one feature. Get one working change.** It replaced the earlier category, “the shipping layer for AI coding agents”, on 16 December 2026 (owner decision, README v2); don’t reuse the old category. The homepage offers three ways in: agents you start yourself, a swarm LangSpan starts, and JSON for scripts. LangSpan has no screen of its own. Name only the four supported hosts: Claude Code, Codex, Grok Build and Antigravity. Do not claim production deployments, faster customer delivery or financial ROI as measured outcomes. Keep the official logo and approved social card without replacing them.
Distinguish authored illustrations, observed behavior and outcomes
the product still needs to demonstrate.
Use the core repository's current mission, implementation status and retained
evidence for product claims. Its published binary availability and live-host verification are
different statements; local edit checks and remote awareness have different
scope. Older status notes do not override newer retained evidence.

The homepage has eight sections: the hero with the install line above the animation, Without and With LangSpan, how it works (messages, conflicting edits, the landing check), many agents in one checkout, supported agents, get started, questions and closing. The install line is the README's, the same on every page: the script first, then Homebrew, npm and by hand. The documentation guide is in `guide/`; every link into the product repository must point to a page that exists there. Show no measured number unless it was measured on the current version, and no dates on results.

## Source and delivery

GitHub Pages serves static HTML, CSS and JavaScript; the whole site has no
build step. The Stageshow demonstration is a React island built separately
from `demo-src/` into the committed `assets/coordination-demo.js`. Read its
[guide](demo-src/README.md) before changing that component. Rebuild with
`npm ci --ignore-scripts` and `npm run build` inside `demo-src`, and keep its
source, generated asset and dependency provenance together.

The bundle and the Motion mini in `assets/vendor/` are used by the film scripts
in `marketing/`, not by a page. Preserve
upstream licences and distinguish actual vendored components from design
guidance. Edit the source files identified in the maintenance guide.
Keep content readable without JavaScript, with keyboard controls and reduced motion.
Check visible playback and pause behavior as well as static screenshots.
Earlier validation documents describe earlier page versions; record the
checks actually run for this revision in `docs/marketing-overhaul.md`.
Use the existing preview and pull-request workflow.
A design refinement follows the established identity and requested scope.
