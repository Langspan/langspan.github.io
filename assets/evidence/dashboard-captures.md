# Dashboard captures on the home page

The home page's dashboard section shows crops of LangSpan's dashboard,
captured from real runs on the owner's Mac. Nothing was staged or edited; each
image is a crop of one capture at 2x, made with Playwright 1.65.1 Chromium and
`cwebp -q 82`. No image shows a home-directory path, an email address or a
token; each capture's page text was checked for them.

## Value: `dashboard-value-{light,dark}.webp`

Captured on 29 November 2026 at 23:39:51 UTC (the view reads "measured Sun
5:39 PM"), light and dark in the same second.

- Dashboard: langspan 0.18.2 from Homebrew (`brew install
  langspan/tap/langspan`, binary SHA-256 `f87bff9a…1919b3`), run read-only with
  `LANGSPAN_AUTOSTART=off` against the coordinator of LangSpan's own shared
  checkout (langspan 0.15.0, never restarted).
- Repository: a fresh clone of Langspan/LangSpan.dev, `--root` at that clone.
  `origin/main` was at `b2e8610` and `origin/trunk` at `5cd2c8e`. GitHub data
  was on (`langspan.dashboardGithub=true`), read through the signed-in `gh`.
  `langspan.dashboardLanded` named `origin/trunk`, the branch LangSpan's agents
  land on, so the view counts what waits there for a release.
- Viewport 800x760 CSS px, so the four figures sit two by two and every
  release's date fits. The crop is the "Value delivered" card from its title to
  the v0.17.0 row: 1500x1180 px.
- Shows: 115 features and 81 fixes released in 24 hours; 2 changes waiting for
  a release (1 feature, 1 fix; 3 not yet on the release branch), the oldest for
  34 minutes; per release, v0.19.0 2 features and 7 fixes, v0.18.2, v0.18.1 and
  v0.18.0 none, v0.17.0 14 and 4.
- The view doesn't name its repository, so the text beside it on the page does.

## Live: `dashboard-live-{light,dark}.webp`

Captured on 29 November 2026 at 21:06:33 UTC from the same coordinator, with
the released langspan 0.17.0 macOS arm64 binary checked against the release's
`SHA256SUMS`: 3 agents active, 1 write held in the last 10 minutes, three
Claude Code lanes on `trunk`.

## Moments: `dashboard-moments-{light,dark}.webp`

Captured on 29 November 2026 with the same 0.17.0 dashboard and coordinator:
scene 28 of 175, "Held then wrote" on `crates/langspan-core/src/lib.rs`
(events 360214 and 360317). Scoreboard: 167 briefings delivered, 2 writes
held, 7 changes heard before editing, 0 messages delivered.
