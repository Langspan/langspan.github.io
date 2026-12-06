# Terminal product refresh

## Acceptance before implementation

Jonathan requested a website refresh using the recent product evidence as part
of the authorized campaign to bring relevant developers to LangSpan.

- The first screen identifies the terminal interface and Claude Code/Codex
  workflow. Keep the approved shipping-layer category and brand.
- Show the real terminal interface with an explicit distinction between
  simulated inputs, native-agent observations and released functionality.
- The quickstart reaches a two-agent swarm: requirements, reviewed setup,
  doctor, launch, a task, permission focus, detach/return and explicit stop.
- Keep the existing source-backed coordination replay and frozen benchmarks.
  Do not turn new releases into a claim of customer savings or causal speedup.
- Retain keyboard access, reduced motion, no-JavaScript content, local links,
  mobile layout and all existing CI gates. Change layout-specific expectations
  only to reflect this stated product requirement.
- Publish through a feature branch and pull request. Verify the deployed
  website before reporting it as available.

## Baseline

Website main `7b80388`, inspected on 6 December 2026, leads with the recorded
activity graph. Its quickstart describes manually opening two agent sessions,
ends at the browser dashboard, and calls the guide version 0.39.0. The installed
product is now version 0.53.0 at core main
`79e97b636ff3ec13419d333dceeeb8a7f24c86b0`. Its published usage guide describes
the terminal swarm launcher for Claude Code and Codex.

The current product study is frozen through 2 December. Its collectors and
private coordinator snapshot do not establish equivalent observations for
4–6 December. Keep that report intact and add a separate product update.

## Media basis

The terminal still is an unchanged decoded frame at 21 seconds from the
retained `live-redesign.mp4`. The real interface receives scripted hook events.
It is a development build captured on 3 December, not a live-agent task or a
recapture of version 0.53.0. The full-size image and source notes remain linked.
The CSS can show a detail at phone width without altering the stored image.

Source notes:
https://github.com/Langspan/LangSpan.dev/blob/e09758f74800bd98198b33a2d7739a76a74e0b00/docs/evidence/native-terminal/README.md

Image SHA-256:
`8e2a91bd56a65254391be4effc20deedd1f5cc23ae9506d3cc5fc8ee7b72070b`.

## Verification

Local static checks passed before the pull request:

- `node review/link-check.mjs`: six public pages, 44 Markdown files and 22
  forwarded anchors.
- `sh tools/assemble-site.sh`: 119 allowlisted public files.
- `node marketing/scripts/audit-dogfood-evidence.mjs`: frozen study counts,
  timing cohorts, daily CI rows and exclusions unchanged.
- `node --check review/product-first-check.mjs` and `git diff --check`.

Browser layout, interaction and accessibility checks run through the existing
pull-request workflows. Their results and deployment state remain unverified
until those runs complete.

The first PR run tested merge candidate `e82eed7d` (head `3b2b464` on base
`7b80388`). Visual design review, hero motion QA, site assembly, binary
availability and release-v02 checks passed. The launch review stopped on a
new offscreen assertion: it mistook the replay's retained autoplay preference
(`playing`) for scheduled animation (`running`). The correction checks both
visibility and scheduled frames, then verifies that elapsed time stays fixed
offscreen and advances after scrolling into view. Playback code is unchanged.

The 1440px desktop hero, 390px phone hero and full phone page from that run
were visually inspected. The terminal detail, source label, install commands,
workflow steps and relocated graph fit the layout. These are browser renders,
not physical-device testing. The corrected interaction check and deployed
site still require verification.

- [Visual review](https://github.com/Langspan/langspan.github.io/actions/runs/47687861539)
- [Launch review](https://github.com/Langspan/langspan.github.io/actions/runs/47687861437)

The second launch review on `fde8435` passed the offscreen clock assertions,
then failed because the native visibility observer had not reported the
scrolled replay as visible. Advancing virtual time does not establish browser
layout completion. The test now waits for the visibility condition with a
five-second deadline, retains all frame and elapsed-time assertions, and
prints viewport, scroll, rectangle and clock evidence if the condition fails.
This check runs before the longer page checks to make any remaining failure
actionable sooner. A local reproduction could not launch: the available
Chromium launcher points to a missing executable. No local browser success
is claimed.

- [Second launch review](https://github.com/Langspan/langspan.github.io/actions/runs/47688927663)

## Delivery and follow-up

Jonathan merged PR #66 on 6 December at 19:11 UTC while that user-journey
failure remained open. Main commit `33e313eae25fb196db2b027242c0b4495e7631b1`
deployed successfully, and the automated live verification passed. A separate
browser inspection reloaded the homepage, followed the quickstart and opened
the product update. All three showed the terminal workflow and dated evidence.
This establishes the refresh's availability; it does not erase the failed
pre-merge test or establish the human motion review required by issue #65.

- [Merged refresh](https://github.com/Langspan/langspan.github.io/pull/66)
- [Deployment](https://github.com/Langspan/langspan.github.io/actions/runs/47689892655)
- [Live verification](https://github.com/Langspan/langspan.github.io/actions/runs/47689892654)

PR #67 carries the observer-wait correction and the motion changes requested
in issue #65. The first follow-up candidate is `06772d9c5340d5fbdbba642d52857992fecbead9`.
Its launch review passed on tested merge candidate
`759a2a68bab2271790255b56c07d41c8fe18cd61`: the visibility and pause/resume
checks, full five-width user journey and scene replay checks completed.
Visual review, assembly and both binary fixtures also passed. This verifies
the condition-based wait on that candidate; it does not independently prove
the precise scheduling cause of the earlier failure.

The integrated motion candidate requires its own CI results. Motion
acceptance, the final candidate and the required phone/desktop playback are
recorded separately in the motion playbook and the pull request.

- [Motion follow-up](https://github.com/Langspan/langspan.github.io/pull/67)
- [Initial follow-up launch review](https://github.com/Langspan/langspan.github.io/actions/runs/47690596053)
