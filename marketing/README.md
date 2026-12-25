# LangSpan marketing production

This directory holds the material around the site: finished recordings, the shared picture, launch texts and the evidence behind published numbers. The pages themselves don't load anything from here.

- `media/`: finished films, recordings and stills, with what each shows and whether it is current.
- `film/social-card.html` and `scripts/social-card.mjs`: the picture shown when somebody shares a link, rendered to `assets/product/social-card.png`.
- `film/social-preview.html`, `scripts/social-preview.mjs` and `story.json`: an earlier preview picture, no longer published.
- `published-assets.json`: source and hash of each published generated file.
- `skills.lock.json`: pinned upstream references and the role of each.
- `parallel-story.json`: an earlier positioning with its research sources.

## Review

A recording must decode, fit its format and be looked at from start to end. Check exact claims, clarity at phone widths, no clipped text and no invented actions. Impeccable and Hallmark findings are advisory where they conflict with the approved brand; report the remaining ones rather than claim certification.

## Dogfooding delivery research

The retained records cover the eight-day observational study of how LangSpan was built while its development team used LangSpan. This is a report about **public GitHub delivery events**, not a claim of production deployment savings or an independent LangSpan treatment effect.

- [Claim ledger, method and exact cohort definitions](evidence/README.md)
- [Frozen summary, daily CI counts and claim boundaries](evidence/dogfood-2026-12-02.json)
- [Frozen 442 PR, 53 release and 38 promotion event records](evidence/dogfood-2026-12-02-events.json)
- [Offline audit of the frozen events](scripts/audit-dogfood-evidence.mjs): `node marketing/scripts/audit-dogfood-evidence.mjs`
- [Live GitHub reconstruction](scripts/collect-delivery-evidence.py), using only Python's standard library
- [Working research manuscript and arXiv readiness plan](research-manuscript.md): **not submitted** and not yet a controlled study
- [LinkedIn/X drafts](dogfood-social.md): not posted or scheduled

The core study reports time from merge to publication of the release selected by tagged commit timestamp. It does not equate GitHub releases with production deployments, infer causal gains from the 54% observational change, or convert the 342 reported promotion changes into a count of independently delivered features. CI runs and negative benchmark results remain visible.
