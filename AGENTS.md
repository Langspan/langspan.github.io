# LangSpan website context

Read [website maintenance](docs/website-maintenance.md) for the product basis,
the source of each page, local preview and the review process.
[docs/marketing-overhaul.md](docs/marketing-overhaul.md) and
[docs/launch-readiness.md](docs/launch-readiness.md) record earlier versions;
they don't describe the current page or product.

## Design workflow

Use Impeccable for page and UI work alongside LangSpan's brand voice.
Use the installed `impeccable-product-pages` guidance or an available
`impeccable` skill. If neither is available, read the
[pinned upstream skill](https://github.com/pbakaus/impeccable/blob/b49177d32788f2dc585c42831d845dacf1ebed2c/.agents/skills/impeccable/SKILL.md)
and the relevant playbook in its `reference/` directory.
Use existing project context when optional tooling cannot run.

Before any motion or media work (an animation, loop, film, still, video,
poster or social card), read the
[LangSpan motion standard](.agents/skills/langspan-motion/SKILL.md). Its
reference is the [motion playbook](docs/motion-playbook.md). Write the timing
before the motion, reuse the page's own components, and check decoded video
against the declared holds and the loop seam, not only stills.

Treat the marketing page as a Persuade surface: explain the coordination
problem, show how LangSpan works and help visitors choose their next step.
Don't list on it what LangSpan can't do; that is in the product repository's
`docs/concepts/limits.md`. What the page does say must be true.

For a substantial change, critique the section being changed, then refine
the relevant layout, typography, copy or interaction. Use audit and adapt
checks for accessibility, performance and screen sizes. Finish with polish
and inspect the rendered result at desktop and narrow sizes. Scale the
review to the change and report only checks actually performed.

## Brand and product basis

The maintenance guide's “Brand and product basis” section supplies the existing direction.
Use the [approved brand assets](assets/brand/README.md) without redrawing them.
Keep the warm-white, near-black, slate and coral identity.
The approved tagline is **Keep your AI coding tools. Get them working together.** Use it word for word, also in page titles and on the social card.
The description of the start page is: "LangSpan is a small program on your computer that connects Claude Code, Codex, Grok Build and Antigravity. Each agent is told what the others are changing, and finished work goes in once it passes your tests."
LangSpan has no screen of its own. Name only the four supported hosts: Claude Code, Codex, Grok Build and Antigravity. Do not claim production deployments, faster customer delivery or financial ROI as measured outcomes. Keep the official logo.
The social card is `assets/product/social-card.png`: the lockup, the tagline and the four hosts. Change it in `marketing/film/social-card.html`, render it with `node marketing/scripts/social-card.mjs`, and update its hash in `marketing/published-assets.json`, the `?v=` query and the alt text in `index.html`.
Distinguish authored illustrations, observed behavior and outcomes
the product still needs to demonstrate.
Use the core repository's current mission, implementation status and retained
evidence for product claims. Its published binary availability and live-host verification are
different statements; local edit checks and remote awareness have different
scope. Older status notes do not override newer retained evidence.

The homepage has six sections and tells the same story as the product's README: the hero with the tagline, the problem, three ideas and the install line; the renamed function from the opening, told with what Codex and Claude Code said in real sessions; the recording of two sessions in one file; how finished work goes in, as a drawing, with the question the person answers first; eight questions with a link to the product repository's `docs/faq.md`; and how to try it with two agents, with the install commands and the footer. The quotes must stay word for word what the agents said, and the texts in terminal frames what the program prints. The page says that LangSpan pushes to the main branch only after the person's yes and how to turn that off, that it runs on macOS and Linux, that each agent sends what it sees to its own AI provider, and how to remove it. What LangSpan doesn't cover is one link in the footer. The install line is the README's: the script first, then Homebrew, npm and by hand. The documentation guide is in `guide/`; every link into the product repository must point to a page that exists there. Show no measured number unless it was measured on the current version, and no dates on results.

## Source and delivery

GitHub Pages serves static HTML, CSS and JavaScript; the whole site has no
build step. Preserve
upstream licences and distinguish actual vendored components from design
guidance. Edit the source files identified in the maintenance guide.
Keep content readable without JavaScript, with keyboard controls and reduced motion.
Check that recordings play and pause as well as static screenshots.
Earlier validation documents describe earlier page versions; record the
checks actually run for this revision in `docs/marketing-overhaul.md`.
Use the existing preview and pull-request workflow.
A design refinement follows the established identity and requested scope.
