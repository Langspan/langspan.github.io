# Profile and repository copy

Use the [canonical product positioning](https://github.com/Langspan/LangSpan.dev/blob/main/docs/positioning.md).
These are proposed settings values for surfaces that require account or
repository administration. Publication of the Markdown profile and website
does not change the account bio, repository About description, pinned
repositories, X or LinkedIn fields.

## LangSpan repositories

The strings below are proposed **GitHub About/settings** values. Changing these Markdown drafts does not update GitHub repository descriptions or the organization bio. The GitHub admin settings must be saved separately.

| Surface | Description | Website |
| --- | --- | --- |
| Langspan/LangSpan.dev | Put several coding agents on one feature. Get one working change. | https://langspan.dev/ |
| Langspan/langspan.github.io | LangSpan website: demos and evidence. Put several coding agents on one feature. Get one working change. | https://langspan.dev/ |
| Langspan/.github | LangSpan organization profile, releases and project links. | https://langspan.dev/ |
| Langspan/homebrew-tap | Homebrew installer for LangSpan. Put several coding agents on one feature. Get one working change. | https://langspan.dev/ |

Suggested core topics: ai-agents, coding-agents, agent-coordination,
multi-agent, git, worktrees, claude-code, codex, mcp, rust, local-first.
Check current topics before editing; preserve relevant existing tags.

## GitHub organization

Description: Put several coding agents on one feature. Get one working change.
Website: https://langspan.dev/
Feature the core repository and product website. Keep the organization logo.

## Personal GitHub

Bio: AI product and engineering leader. Building LangSpan.
Website: https://jon-lange.github.io/
Personal profile repository description: AI products and systems that help teams ship. Building LangSpan.
Portfolio repository description: Personal portfolio: LangSpan, independent AI products, engineering and writing.

## npm package pages and publisher profile

**Package metadata, not account bio:** The published package descriptions come from
`LangSpan.dev/packaging/npm/package.json` and
`LangSpan.dev/clients/typescript/package.json`. The release workflow stages and
publishes them on a versioned tag. Changes on `trunk` are not retroactively
applied to existing npm versions.

- `langspan` description: “LangSpan: Put several coding agents on one feature. Get one working change. Installs the verified native CLI for macOS and Linux.”
- `langspan` homepage: https://langspan.dev/
- `@langspan/client` description: “Typed TypeScript client for LangSpan. Put several coding agents on one feature. Get one working change.”
- Keep versioned package READMEs accurate: installation and API limits still matter.

The npm publisher's account settings are a separate identity. For a personal
publisher, keep the account identity linked to its owner and personal website,
not artificially renamed as the product. If npm supports a homepage setting,
use the appropriate personal or organization website. Do not alter credentials,
trusted-publisher settings, MFA, or owners for a marketing rewrite.

## X personal profile

Keep the personal identity independent of an employer's branding.

Bio: AI engineering leader. I write about what’s worth building, how teams actually ship it, and the messy part in between. Building @LangSpanHQ.
Website: https://jon-lange.github.io/

Pinned-post draft: use the X draft in [social-copy.md](social-copy.md).
Do not post it without approval.

## LinkedIn personal profile

Keep the current professional headline and employment experience. Add LangSpan
as an independent Featured project with https://langspan.dev/ as the link.

Title: LangSpan — Put several coding agents on one feature. Get one working change.
Description: Coding agents can finish tasks without delivering a working feature. LangSpan coordinates their changes and verifies the combined code before landing. Keep existing agents, Git and CI.

Use the [LinkedIn draft](social-copy.md#linkedin) for a project update only
when posting is approved. Do not conflate independent work with an employer.

## Boundaries

The current core is Apache-2.0. No new enterprise offering or future pricing
promise is announced. Remote publications exclude source contents; the
agent provider's data handling is separate. The 5+5 topology is an
illustration, and planned wait-and-revalidate behavior and comparative
benchmark outcomes are not shipped results.
