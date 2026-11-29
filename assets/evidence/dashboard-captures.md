# Dashboard captures on the home page

`assets/product/dashboard-{live,value,moments}-{light,dark}.webp` are crops of
LangSpan's dashboard, captured on 29 November 2026 from one real run on the
owner's Mac. Nothing was staged or edited; each image is a crop of a 2400x1520
capture (1200x760 CSS px at 2x), made with `ffmpeg` and `cwebp`.

- Coordinator: the one that LangSpan's own shared checkout uses (langspan
  0.15.0), where several Claude Code agents were building LangSpan. It was read,
  never restarted.
- Dashboard: the released langspan 0.17.0 macOS arm64 binary, checked against
  the release's `SHA256SUMS`, run read-only against that coordinator's state
  directory with `--root` at a checkout of Langspan/LangSpan.dev. 0.15.0 has no
  Value or Moments view.
- Live: 3 agents active, 1 write held in the last 10 minutes, three Claude Code
  lanes on `trunk`.
- Value: 129 features and 84 fixes released in 24 hours, 3 changes waiting for
  a release, the oldest for 1.2 hours.
- Moments: scene 28 of 175, "Held then wrote" on
  `crates/langspan-core/src/lib.rs` (events 360214 and 360317). Scoreboard: 167
  briefings delivered, 2 writes held, 7 changes heard before editing, 0
  messages delivered.

No image shows a home-directory path, an email address or a token.
