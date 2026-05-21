# Registry policy

This document governs how skills are added, owned, transferred, and removed in `csk-registry`. Familiarize yourself with it before submitting.

## Naming

- **Format**: `^[a-z0-9]([a-z0-9-]*[a-z0-9])?$` — kebab-case lowercase, ASCII alphanumeric with single hyphens between segments.
- **Length**: 2–40 characters.
- **No** leading hyphen, trailing hyphen, or doubled hyphens (`--`).
- **Must** match the filename: `skills/<name>.toml`.

Examples: `handoff`, `code-review`, `sql-explain`, `tdd-loop`.
Not allowed: `Handoff`, `code--review`, `-foo`, `foo-`, `x`.

## Ownership

- The **maintainer** field in the TOML records who is responsible for the listing. This is the GitHub handle of the original submitter.
- The maintainer can update their own listing (description, tags, categories, source, default ref) by opening a PR.
- A **transfer** of maintainership requires a PR with explicit approval from both the current maintainer and the new one, plus sign-off from the registry maintainer (@pformoso-deus-ai).

## First-come-first-served

- Names are allocated on the order PRs are merged.
- The registry does not arbitrate trademark, brand, or fame claims preemptively.

## Reclamation

A name can be **reclaimed** by another submitter if all of the following hold:

1. The current listing's `source` has been unreachable or the resolved `SKILL.md` has been missing for **30+ consecutive days**.
2. The current maintainer has not responded to an issue or PR notice within those 30 days.
3. The new submitter opens an issue clearly stating intent to reclaim.

The registry maintainer (@pformoso-deus-ai) arbitrates reclamation disputes.

## Forks

A fork of an existing skill **must use a different name**, unless the original maintainer has explicitly transferred or relinquished the name. We accept differentiated forks (e.g. `handoff` vs `handoff-async`) but not silent shadowing.

## Removal

The registry maintainer reserves the right to **remove or transfer** any listing for, but not limited to:

- Malicious code or install scripts in the linked source.
- Confirmed copyright or trademark violations.
- Spam, deceptive descriptions, or impersonation.
- Abandoned listings that meet the reclamation criteria.
- Anything the maintainer judges to be acting in bad faith toward the community.

Removal decisions are documented in the commit that drops the file.

## Out of scope

- Verification of skill behavior or quality. The registry confirms *the URL points at something that looks like a skill*; it does not endorse outcomes.
- Hosting of skill code. Skills live in their own git repos; this registry only carries metadata.
- Paid listings, sponsorships, advertising. The registry is and will remain free.
