# Building LangSpan with LangSpan — share drafts (not published)

Publish these **only after the case study is live** at https://langspan.dev/case-study.html. Pair posts with the approved LangSpan social card or a screenshot of the published case-study page. Do not create a false 54%-faster-product thumbnail.

## LinkedIn — founder / engineering leader

We used LangSpan to build LangSpan. Then we looked at what actually shipped.

From November 25 to December 2, the project published 53 GitHub releases. Across two four-day windows, we matched PR merges to releases by tagged commit timestamp. The median wait from merge to publication fell from 2h 52m to 1h 20m.

That's roughly a 54% shorter observed interval.

Is LangSpan the reason? We can't claim that. We also changed release automation, promotion batching, CI and how our agents work together. The CI failure rate didn't steadily improve either.

Which is exactly why I wanted to publish the work.

AI makes writing code faster. But enterprises don't invest in code volume; they invest in working software, reliability and time to market.

The question I'm trying to answer with LangSpan is: how much agent-generated work actually makes it into a verified release, at what cost and with how much repair?

We published the timeline, the sources, the calculation and the counterexamples. Next comes a controlled comparison and outside teams.

Read the field notes: https://langspan.dev/case-study.html

## LinkedIn — shorter / CTO framing

AI coding ROI shouldn't be measured in lines of code or agent tasks completed.

We built LangSpan while using it to coordinate parallel coding agents. In eight days we published 53 releases, and our observed median merge-to-release interval shortened from 172 to 80 minutes as our delivery pipeline evolved.

We also saw CI failures and changed release automation, so we're **not** claiming LangSpan caused that improvement.

Here's the bigger question: of all the changes coding agents attempt, how many become verified, releasable software—and what does that conversion cost?

Our public case study includes methodology, limitations, and a benchmark where LangSpan showed no build-success advantage and used more tokens.

https://langspan.dev/case-study.html

## X — personal post

We built LangSpan with LangSpan.

53 GitHub releases in 8 days. Median merge to publication, matched by tagged commit time: 172 min → 80 min.

Not a 54% LangSpan speedup claim. We also changed automation, batching and CI.

Here's the data, the setbacks and what we're testing next:
https://langspan.dev/case-study.html

## X — product account thread

1/ AI agents can write code fast. That doesn't mean their combined work is ready to ship.

We built LangSpan while running parallel coding agents. Here's what our GitHub history actually shows.

2/ Nov 25–Dec 2: 53 published releases.

Matching releases by tagged commit time, our median wait from merge to publication fell from 172.3 min to 79.7 min across two four-day windows.

3/ We didn't isolate LangSpan as the cause. During the same period, we changed release PR auto-merge, trunk promotions, gates and tests. CI failure rates were uneven.

4/ A 10-agent local comparison is a useful counterexample: both LangSpan and a plain shared checkout passed 5/5 combined builds. LangSpan used more tokens.

5/ Our next metric isn't PR count. It's **verified delivery yield**: started work that meets its acceptance test and reaches a verified release, with time, repair, cost and stability beside it.

Full source-backed case study: https://langspan.dev/case-study.html

## Press / outreach one-paragraph summary

Open-source LangSpan coordinates parallel AI coding agents and checks their combined work before landing. In a self-study of development from November 25 to December 2, 2026, the project published 53 GitHub releases. Matching each main-branch merge to the release with the next tagged commit timestamp, the median wait from merge to publication decreased by about 54% across two four-day windows. The result is **observational**, not a causal estimate of LangSpan's effect: release automation, promotion batching and CI changed at the same time. The study reports failures, benchmark counterexamples, methods and source links.

## Usage and claims guardrails

- Never replace “observed interval” with “LangSpan made us 54% faster.”
- Never treat a GitHub release as production deployment or a customer feature.
- The 38 promotion batches / 342 reported changes are not independently verified feature counts.
- Keep posts factual; do not claim cost savings or enterprise features that aren't shipped.
- Link the published evidence before asking for outside teams to participate.
- Do not auto-post from this file. An account owner approves channel copy and publication.
