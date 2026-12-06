# LangSpan delivery-value positioning

Working editorial guide for the website, social channels and the public field notes. The **canonical product contract** remains [the core repository's positioning](https://github.com/Langspan/LangSpan.dev/blob/main/docs/positioning.md). Do not let this supplementary document override released functionality or published proof.

## Message hierarchy

- **Category:** The shipping layer for AI coding agents.
- **Plain-language promise:** AI agents write code faster. LangSpan helps make their work shippable.
- **Mechanism:** Bring related work to agents while they edit, hold supported overlapping or stale writes, keep changes attributable, and check the combined tree before landing.
- **Enterprise reason to care:** More generated code is not necessarily more accepted, releasable software. The goal is higher verified delivery yield from existing engineering and AI spending.
- **Observed proof:** While building LangSpan with LangSpan, we matched PR merges to releases by tagged commit timestamp. The median wait from merge to publication fell from 172.3 to 79.7 minutes across two four-day windows. Release automation, batching and CI changed at the same time. This **does not** demonstrate LangSpan caused the reduction.
- **Evidence link:** [Public case study](https://langspan.dev/case-study.html) and [method/source ledger](evidence/README.md).

The former “Your agents. On the same page.” remains a memorable historical phrase, but the December 2 core contract retires it as the public headline. Keep the shipping-layer positioning consistent.

## Pitches by audience

**Developer, 10 seconds:** “Running several coding agents? LangSpan tells them what changed, catches overlapping edits, and checks their combined work before it lands. Keep the agents and Git you already use.”

**VP Engineering, 30 seconds:** “Your AI agents can finish assignments without producing one working feature. LangSpan coordinates related changes and checks the integrated result before landing, so you can focus on accepted software instead of counting generated code. We're measuring the effect on rework, delivery time and cost rather than assuming it.”

**CTO, 45 seconds:** “The economic problem isn't generating code. It's converting more agent-generated changes into reliable, reviewed, releasable software. LangSpan is an open-source shipping layer that connects existing coding agents to their colleagues' work and to exact-tree integration checks. We used it while building LangSpan; our release interval improved while several other parts of the pipeline changed. Our next step is proving LangSpan's incremental effect with controlled and external comparisons.”

**Investor, 30 seconds:** “AI vendors compete to produce code. We focus on the conversion of that output into verified software releases. LangSpan starts with coordination and safe integration, works with existing agents and Git, and creates an opportunity to measure delivery yield. We have observable internal delivery history, but causal ROI and enterprise controls remain open hypotheses.”

## What differentiates the product today

| Common alternative | What it handles | LangSpan's relevant addition | Boundary |
| --- | --- | --- | --- |
| More coding agents | Produces changes faster | Coordinates related work and checks combined output | Starts Claude Code and Codex in tmux panes; the lead agent plans and delegates |
| Worktrees | Isolates edits | Shares relevant activity and interface notices across supported sessions | Does not guarantee semantic compatibility |
| Shared checkout | Makes work immediately visible in files | Adds session attribution, supported stale-write protection, contextual notices and landing checks | In one 10-agent task family it did **not** outperform the plain checkout |
| Git + CI | Versions and validates committed code | Pre-commit coordination and exact integration-tree checking before landing | Complements, does not replace, Git reviews/CI |
| Manual messages | Humans relay context | Native briefings/messages in supported agent sessions | Doesn't eliminate human design decisions |

Do not assert LangSpan is the only tool with these features or that any named competitor lacks them. Test competitor-specific claims from current product documentation.

## Competitive and economic context

The category is contested: [Cork](https://corkcli.com/blog/coordinate-ai-coding-agents-across-team) already advertises agent coordination, semantic notices, held writes, a tested push path and work/cost recap. We must not imply those are exclusive to LangSpan or compare unrelated benchmarks. Our potential moat is **verified delivery outcomes and attributable, privacy-conscious evidence**, neither of which is yet a proven customer benefit. See [competitive evidence and business scenario](competitive-positioning.md).

In buyer discovery, an explicitly hypothetical 100-engineer model (2.5 hours/week of repair, 20% reduction, 48 weeks, $170/hour) yields **2,400 engineering hours or $408,000 in theoretical capacity value**. These are assumptions, not observed LangSpan savings, and recovered hours are not cash savings.

## Claim rules for campaigns

**Say:** observed shorter merge-to-release interval; 53 published GitHub releases in the frozen period; held-write recordings; product checks exact integrated trees; our outcomes are being measured.

**Do not say:** LangSpan made releases 54% faster; 53 customer features; 342 independent features; production deployments increased; LangSpan reduced token cost or human effort; enterprise-wide policy and audit reporting already ship.

Describe the CI deterioration in the first case study. The more credible story is an engineering system evolving in public, not a universal win.

## Research program: verified delivery yield

Pre-register individual work units, task difficulty and acceptance tests. **Verified delivery yield** is the share of started work units that pass their oracle and are actually included in a verified release. Monitor p50/p90 task-to-release time, repair/relay effort, release and production stability, and total human + token + CI cost alongside it. Never substitute releases or PR count for verified units.

Compare plain shared checkout, worktrees and LangSpan on matched task families with the same models, agents and release automation. Follow with an opt-in 3–5 team external study. Avoid claiming an ROI until a matched, externally reviewable measurement supports it.


## Terminal entry point

The released terminal launcher makes the developer pitch more concrete:
“Start Claude Code and Codex together. Give a lead the task. Keep the work
attributable and check the combined changes before landing.”

Keep “the shipping layer for AI coding agents” as the category. The TUI is
how a developer first uses that layer, not evidence of faster customer delivery.
The native swarm captures are qualification runs with small samples and
version-specific limits. See the [product update](https://langspan.dev/product-update.html).

Test three messages in relevant channels: starting and supervising a swarm,
protecting work in a shared checkout, and checking the integrated result.
Compare relevant visits and voluntary successful trials. Stars indicate
interest; they do not establish installation, retained use or a causal win.
