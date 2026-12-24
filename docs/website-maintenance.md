# Website maintenance

The home page is `index.html`, styled by `assets/product-first.css` and `assets/product-first.js`. The documentation guide is in `guide/`, and `case-study.html` is the delivery study. Use the current release and source when updating claims.

**Put several coding agents on one feature. Get one working change.**

That tagline (README v2, 16 December 2026) replaced the earlier category, “the shipping layer for AI coding agents”, and the older lines this guide quotes below. Copy from before that date describes earlier versions of the site.

[![Latest stable release](https://img.shields.io/github/v/release/Langspan/LangSpan.dev?style=flat-square&labelColor=151513&display_name=tag&sort=date&color=A34A34)](https://github.com/Langspan/LangSpan.dev/releases/latest) [![Website deployment on main](https://github.com/Langspan/langspan.github.io/actions/workflows/pages.yml/badge.svg?branch=main&event=push)](https://github.com/Langspan/langspan.github.io/actions/workflows/pages.yml) [![Live-site verification](https://github.com/Langspan/langspan.github.io/actions/workflows/verify-live-marketing.yml/badge.svg?branch=main&event=push)](https://github.com/Langspan/langspan.github.io/actions/workflows/verify-live-marketing.yml) [![Project website](https://img.shields.io/badge/website-langspan.dev-3F3E44?style=flat-square&labelColor=151513)](https://langspan.dev/)

<sub>The release badge tracks the core product. See the [marketing toolchain](../marketing/skills.lock.json) for vendored components and upstream revisions.</sub>

The [canonical product positioning](https://github.com/Langspan/LangSpan.dev/blob/main/docs/positioning.md)
owns public messaging and evidence boundaries.

<a href="https://langspan.dev/#edit-coordination">
  <picture>
    <source media="(max-width: 600px) and (prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="../assets/product/langspan-card-compact-dark-still.svg">
    <source media="(max-width: 600px) and (prefers-reduced-motion: reduce)" srcset="../assets/product/langspan-card-compact-light-still.svg">
    <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="../assets/product/langspan-card-compact-dark.svg">
    <source media="(max-width: 600px)" srcset="../assets/product/langspan-card-compact-light.svg">
    <source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="../assets/product/langspan-card-dark-still.svg">
    <source media="(prefers-reduced-motion: reduce)" srcset="../assets/product/langspan-card-light-still.svg">
    <source media="(prefers-color-scheme: dark)" srcset="../assets/product/langspan-card-dark.svg">
    <img src="../assets/product/langspan-card-light.svg" alt="LangSpan: in a shared checkout Agent A holds src/auth/session.ts, Agent B’s overlapping request is refused, and B independently chooses tests/session.test.ts." width="1300">
  </picture>
</a>

*An authored 12-second illustration of local coordination, not a session recording.
[Explore each step](https://langspan.dev/#edit-coordination) with Play, Pause and Replay, or open
the motionless [light](../assets/product/langspan-card-light-still.svg) or
[dark](../assets/product/langspan-card-dark-still.svg) version.*

## Marketing media

The [marketing workspace](../marketing/README.md) owns the canonical demonstration narrative, version-pinned production tools, film plans, reviewed export manifest and launch copy. The home page shows `assets/product/claude-code-statusline.*`. The existing four README-native ChanMeng cards remain lightweight and reproducible.

## Work on the site

GitHub Pages serves static HTML, CSS and JavaScript. The generated demonstration
bundle is committed, so previewing or deploying the site needs no package
installation or whole-site build.

Only the public site is published. The `Deploy website` workflow
(`.github/workflows/pages.yml`) runs `tools/assemble-site.sh`, which copies
`index.html`, `case-study.html`, `404.html`, `robots.txt`, `sitemap.xml`,
`CNAME`, `assets/` and `guide/` into `_site` and deploys that folder. Documentation, review scripts, marketing
sources, `demo-src/` and agent instructions stay in the repository and are not
served. A new public file outside `assets/` and `guide/` must be added to that script.
Run `sh tools/assemble-site.sh` to check the allowlist and the page's local
references before opening a pull request.
It first runs `review/web-rules-check.mjs`, which holds the HTML and CSS to
LangSpan's interaction rules: zoom is never disabled; every animation and
transition sits inside `@media (prefers-reduced-motion: no-preference)`; nothing
eases in (enter and exit on `cubic-bezier(0.23, 1, 0.32, 1)`); no
`transition: all`; and every `:hover` rule sits inside `@media (hover: hover)`.
`review/motion-static-check.mjs`, part of `review/site-check.mjs`, opens each
page with `?motion=static` and fails if anything still moves or any text stays
invisible.

Serve the repository root for a preview, for example:

```sh
python3 -m http.server 8080 --bind 127.0.0.1
```

Open `http://127.0.0.1:8080/`. JavaScript adds the animations; the page's copy,
setup instructions and a still remain available without it. Reduced-motion preferences
and `?motion=static` present the stories without animated playback.

The Stageshow demonstration is used by the film scripts in `marketing/`, not by
a page. When changing its source, rebuild that one asset:

```sh
cd demo-src
npm ci --ignore-scripts
npm run build
```

This runs the pinned esbuild tool through `demo-src/build.mjs`, producing
`assets/coordination-demo.js`. Commit source and generated output together.
There is no React application build for the rest of the site. The
[demo guide](../demo-src/README.md) describes mounting, playback, fallback and
the shared pause control; its [source manifest](../demo-src/UPSTREAM.json)
records the pinned upstream files and the one local `Stage` extension.

| File | Purpose |
| --- | --- |
| `index.html` | Home page: hero with the install line, Without and With LangSpan, how it works, one checkout, supported agents, get started, questions and closing |
| `guide/` | Documentation guide. `marketing/scripts/build-guide-chrome.py` writes the shared header and footer, `marketing/scripts/build-guide-reference.py` the command and tool tables from the product repository |
| `case-study.html`, `assets/delivery-study.css`, `assets/study-receipt.js` | The delivery study |
| `assets/product-first.css`, `assets/product-first.js` | Home page layout, light and dark themes, the hero loop clock, camera and inspector, and `window.LangSpanHero` |
| `assets/evidence/hero-slice.json` | The recorded event slice the hero flows over; every hero card and wire cites its seq numbers. Export it with `marketing/scripts/export-hero-slice.py` and turn it into the clock with `marketing/scripts/build-hero-timeline.py` |
| `demo-src/` | React demonstration source, selected Stageshow kit, pinned dependencies and build script |
| `assets/coordination-demo.js` | Generated, self-contained Stageshow demonstration bundle |
| `assets/vendor/motion-14.14.0/` | Pinned Motion mini build, license and provenance |
| `assets/fonts/inter-5.2.5/` | Self-hosted Inter variable font (Latin subset), OFL licence and provenance |
| `assets/brand/` | Exact approved SVG kit, reference image and organization avatar |
| `assets/product/` | Existing animated README illustrations, social preview card, and the Claude Code status bar and story recordings (WebM, MP4 and PNG poster, converted from the GIFs in LangSpan.dev `docs/assets/recordings/`) |
| `docs/marketing-overhaul.md` | Redesign decisions, source provenance and recorded verification |
| `docs/readme-animation.md` | Card storyboard, source references, embedding and verification |

Earlier refresh and validation documents record earlier versions of the site;
they do not establish that this redesign passed those checks. Record new
verification in `docs/marketing-overhaul.md`, and distinguish source inspection
from rendered browser checks.

## Brand and product basis

The updated supplied “Swarm Weave” kit anchors the site: warm white `#F4F3EF`,
near-black `#151513`, slate `#3F3E44` and coral `#D87859`.
The [brand assets](../assets/brand/README.md) use the updated supplied SVG kit
verbatim, including its outlined lettering and palette. `langspan-avatar.png`
is a padded export of that mark for GitHub.
Keep the supplied mark and wordmark intact. The page's composition, copy and
product scenarios were created for LangSpan. Stageshow supplies selected scene
components; living-canvas informs the hero's visual storytelling rather than
supplying a copied runtime. Their provenance and licences are recorded with
the implementation.

Install commands follow the product's
[README](https://github.com/Langspan/LangSpan.dev/blob/main/README.md): the
script first, then Homebrew, npm and by hand. The script runs `langspan setup`,
which shows its plan and asks once.
[Implementation status](https://github.com/Langspan/LangSpan.dev/blob/main/docs/IMPLEMENTATION_STATUS.md)
holds what is verified and what isn't, and
[the mission](https://github.com/Langspan/LangSpan.dev/blob/main/docs/mission.md)
the problem and the goal. The home page lists the four supported hosts: Claude
Code, Codex, Grok Build and Antigravity. Other hosts, and rows for hosts
LangSpan doesn’t offer, stay off the page.

Supported edit checks do not cover every filesystem write. Writes outside the
hooks and edits approved after a hold expires can proceed; shell coverage is
partial. The host's own permissions still decide what can run. Keep those
limits and current availability near setup without making the product story
an engineering manual.

Copy follows the canonical mission, approved brand and Impeccable guidance:
one clear headline, then sentences that name the agent, file and action.
Derive current behavior from implementation and evidence rather than assuming
older documentation or a passing parser test proves a live-host outcome.

## Review changes

Page and UI work uses [Impeccable](https://github.com/pbakaus/impeccable)
for design critique, focused refinement and final review alongside the existing
brand and product evidence. [AGENTS.md](../AGENTS.md) records the workflow for
contributors and coding agents.

Check the hero and every demonstration step, Play/Pause, Replay, keyboard
controls, copy fallback and setup choices. Inspect desktop and narrow layouts,
normal and reduced motion, JavaScript disabled, and behavior when the page or
demonstration is offscreen. Keep availability beside setup. Report only checks
actually performed, with the source revision and remaining limitations.
Publish through a feature branch and pull request to this GitHub Pages repo.

To run the pull-request checks on your computer, install the pinned browser
tools once, serve the site and run the checks:

```sh
npm install --prefix review --no-save --ignore-scripts playwright@1.65.1 axe-core@4.10.3 puppeteer-core@24.39.0
npx --prefix review playwright install chromium
python3 -m http.server 8123 --bind 127.0.0.1 &
node review/link-check.mjs
node review/site-check.mjs
```

The visual design review runs two pinned outside audits, Hallmark and Taste
Skill. To run them, check out the commits that
`.github/workflows/visual-design-review.yml` names and run its commands. Their
output folders (`visual-review-output/`, `.taste-skill/`, `.hallmark/`) are
ignored by Git.

## Release links

The stable release page is https://github.com/Langspan/LangSpan.dev/releases/latest. On the website, `assets/latest-release.js` asks the public latest-release API once per page load and updates the version label and its link. If the API is unavailable or the release is incomplete, the label reads “Releases” and links the latest release. A new release does not require a website deployment. Capability and evidence statements remain versioned and are reviewed separately.
