# Contributing a skill to csk-registry

Adding a skill is a single PR. Walk through the checklist below.

## Before you submit

- Your skill must live in a **public** git repository with a `SKILL.md` at the root (or at the `subdir` path you'll specify).
- Pick a name that follows the rules in [REGISTRY.md](REGISTRY.md): `[a-z0-9-]{2,40}`, no leading/trailing/doubled hyphens.
- Confirm the name isn't already in [`skills/`](skills/).
- Pick **at least one** category from [`categories.toml`](categories.toml). If your skill genuinely doesn't fit, open an issue proposing a new category before submitting.

## Submission flow

1. **Fork** this repo.
2. Copy [`schema.toml`](schema.toml) into `skills/<your-name>.toml` (the filename must match the `name` field).
3. Fill in every required field. See [`skills/handoff.toml`](skills/handoff.toml) for a working example.
4. Open a PR.
5. CI runs [`scripts/validate.py`](scripts/validate.py) against your file. Fix any reported issues by pushing follow-up commits.
6. GitHub Copilot leaves a review comment with judgment-level feedback (description quality, naming, duplicate detection). Address it if needed.
7. The registry maintainer (@pformoso-deus-ai) reviews and merges.
8. On merge, the publish workflow rebuilds `index.json` and deploys it; your skill is discoverable via `csk search` and installable via `csk add <name>` within minutes.

## What CI checks

| Check | Failure mode |
|---|---|
| TOML parses | Block |
| Required fields present | Block |
| `name` matches the kebab-case regex + length bounds | Block |
| `name` matches the filename | Block |
| `name` unique against existing listings | Block |
| `description` ≤ 140 characters | Block |
| `license` is a recognized SPDX identifier | Block |
| `categories` all in [`categories.toml`](categories.toml), ≥ 1 | Block |
| `source` URL reachable (HTTP HEAD) | Block |
| `SKILL.md` exists at the resolved path (for GitHub sources) | Block |

## What Copilot reviews

See [`.github/copilot-instructions.md`](.github/copilot-instructions.md) for the exact prompt. In short: description quality, naming clarity, categorization fit, duplicate-or-overlap detection, and abuse signals.

## Updating your listing

To change anything in your existing listing (new description, new categories, new default ref, new source URL), open a PR that touches your `skills/<name>.toml`. CI re-validates; you get re-merged.

## Removing your listing

Open a PR deleting `skills/<name>.toml` with a short note in the description explaining why (project archived, name handed off, etc.). The maintainer will confirm and merge.

## Asking for help

For policy questions, open a Discussion. For bugs in the validation tooling, open an Issue.
