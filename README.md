<img src="assets/brand/langspan-lockup-light.svg" alt="LangSpan" width="288" height="80">

# langspan.dev

**The shipping layer for AI coding agents.**

Run AI coding agents in parallel. Ship one build that works.

LangSpan starts Claude Code and Codex in tmux panes from a terminal control interface. It coordinates their edits and shared task ledger, keeps changes attributable, and checks the combined work before landing. We use it to build LangSpan: a [38-change batch](https://github.com/Langspan/LangSpan.dev/pull/1029) reached main and shipped in [v0.33.0](https://github.com/Langspan/LangSpan.dev/releases/tag/v0.33.0). This records a shipped release, not a measured customer time-to-market improvement.

[![Latest stable release](https://img.shields.io/github/v/release/Langspan/LangSpan.dev?style=flat-square&labelColor=151513&display_name=tag&sort=date&color=A34A34)](https://github.com/Langspan/LangSpan.dev/releases/latest) [![Website deployment on main](https://github.com/Langspan/langspan.github.io/actions/workflows/pages.yml/badge.svg?branch=main&event=push)](https://github.com/Langspan/langspan.github.io/actions/workflows/pages.yml) [![Live-site verification](https://github.com/Langspan/langspan.github.io/actions/workflows/verify-live-marketing.yml/badge.svg?branch=main&event=push)](https://github.com/Langspan/langspan.github.io/actions/workflows/verify-live-marketing.yml) [![Project website](https://img.shields.io/badge/website-langspan.dev-3F3E44?style=flat-square&labelColor=151513)](https://langspan.dev/)

This is the source for [langspan.dev](https://langspan.dev/). The product, downloads, source code and quickstart live in [Langspan/LangSpan.dev](https://github.com/Langspan/LangSpan.dev). LangSpan complements existing coding agents, Git and CI; it does not deploy production software.

[Documentation](https://langspan.dev/guide/) · [Visit the product site](https://langspan.dev/) · [Get LangSpan](https://github.com/Langspan/LangSpan.dev/releases/latest) · [Website maintenance](docs/website-maintenance.md)

## Current product and evidence

The [swarm quickstart](https://langspan.dev/guide/quickstart.html) follows the terminal workflow. The [product update](https://langspan.dev/product-update.html) separates released behavior, native-agent observations, controlled fixtures and the recent repair evaluations.

## Dogfooding delivery study

[Building LangSpan with LangSpan](https://langspan.dev/case-study.html) is the public observational report. The [frozen evidence record](marketing/evidence/dogfood-2026-12-02.json), [method and limits](marketing/evidence/README.md) and [reproducible collector](marketing/scripts/collect-delivery-evidence.py) live in this repository. The observed shorter merge-to-release interval does not establish a LangSpan-specific improvement or production ROI.
