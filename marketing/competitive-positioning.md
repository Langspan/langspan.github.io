# Market and competitive evidence — December 2, 2026

This is a research note, not a comparison based on independent benchmark testing. Product claims from competitors describe what they advertise, not independently verified behavior. Recheck the source pages when publishing a comparison.

## The category is not vacant

**Cork** is the closest confirmed alternative. Its [October 2026 description of the coordination layer](https://corkcli.com/blog/coordination-layer-ai-coding-agents) describes a cross-tool mechanism that observes agents, understands source relationships and intervenes mid-work. Its [team coordination page](https://corkcli.com/blog/coordinate-ai-coding-agents-across-team) advertises live awareness, held writes, semantic lint, agent briefings, an agent-to-agent messaging layer and an instrumented \`git push\` flow that rebases, tests and pushes. [Its dashboard page](https://corkcli.com/blog/see-what-all-ai-coding-agents-are-doing) also describes recap of work and costs, and claims a **53% reduction in tokens** in its own 12-agent benchmark. That result is a **vendor-reported benchmark** from a different task setup; it is not directly comparable to LangSpan's 10-agent results.

LangSpan therefore **cannot claim** to be the only tool coordinating coding agents, preventing overlapping writes, sharing semantic notices, providing landing gates, or showing delivery/usage information. Nor should it imply Cork does not serve enterprise teams.

The meaningful claim today is specific and verifiable: LangSpan is an Apache-2.0, local-first shipping layer that complements existing agents and Git, provides supported edit protection, session attribution, source notices and exact-tree landing checks. The public repository includes retained technical runs and a candid, reproducible observational account of its own delivery pipeline. Those are facts about LangSpan, **not proof of superiority over Cork**.

## Where an actual differentiation might emerge

| Dimension | Current evidence | Market opportunity | Proof still needed |
| --- | --- | --- | --- |
| Integrated delivery | Exact-tree landing gate and promotion toward a reviewed release; tagged releases exist | Demonstrate that more attempted work becomes release-ready | Work-unit-to-verified-release ancestry and independent oracles |
| Evidence integrity | Recorded host captures, preserved controlled trials, public GitHub history, and negative results | Build a trusted engineering measurement practice | Reproducibility by outside reviewers, task coverage |
| Engineering economics | Token and CI records exist in portions of the product; no validated ROI | Compare cost per *accepted* release-bound change | Complete human effort, retry, test, failure and rollout cost |
| Enterprise adoption | Current local-first, no account requirement, opt-in remote awareness | Demonstrate privacy-preserving, cross-team usefulness | External field study; no claim of shipped hosted controls |
| Buyer narrative | Coordination is the mechanism; verified delivery is the value hypothesis | Speak to CTOs and VPs about capacity, risk and throughput | Better outcomes on matched tasks and external teams |

**Category framing is not the moat.** “The shipping layer for AI coding agents” is useful because it connects technical coordination to delivery, not because it is a protected technical category. What might become defensible is trusted data on what agents attempted, what actually integrated, what passed, what was released, at what cost, and where interventions made a difference. That data pathway must be built and validated. It is not a present-tense feature claim.

## The buyer's question

> When we double our AI coding capacity, does verified delivery actually rise? Does the operating cost per accepted feature fall without higher instability?

The buyer does not need another output counter. They need evidence explaining the gap between attempted agent work and accepted software. The product must first prove that its coordination layer measurably changes the gap.

DORA's [2025 report](https://dora.dev/research/2025/dora-report/) describes AI as an amplifier of existing organizational systems. [Its March 2026 qualitative analysis](https://dora.dev/insights/balancing-ai-tensions/) notes that effort saved in initial code production is often spent on verification and auditing. This provides context for the problem; it is **not independent validation of LangSpan's solution**.

## Enterprise economics: scenario, not observed savings

An illustration for buyer discovery only:

- 100 engineers
- 2.5 hours per engineer per week on avoidable coordination/integration repair (hypothetical)
- 20% reduction due to improved process or tooling (hypothetical)
- 48 working weeks, $170 fully-loaded hourly cost (hypothetical)

\`100 × 2.5 × 0.20 × 48 = 2,400 recovered hours\`; valued at \`2,400 × $170 = $408,000\` in **theoretical engineering capacity**. Not booked cash savings, attributable LangSpan ROI, a performance forecast or a customer quote. Subtract tools, onboarding, agent, CI and intervention costs; then ask whether the recovered effort actually increased the delivery of accepted capabilities.

## Publication discipline

**Now:** Link the first observational case study and technical benchmark evidence; share the failure counter-signal and 10-agent counterexample.

**Next:** Run [the pre-existing field study #934](https://github.com/Langspan/LangSpan.dev/issues/934) and [cost comparison #935](https://github.com/Langspan/LangSpan.dev/issues/935) with independent oracles and consistent workflow automation.

**Only after that:** Publish time/cost benefits, comparative superiority, or an enterprise ROI estimate if results support them, including failed task families and relevant overhead.
