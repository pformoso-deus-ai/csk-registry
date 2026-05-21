# Copilot review instructions

These instructions guide GitHub Copilot's code review of pull requests in this repository. They complement the deterministic CI checks in `scripts/validate.py` (TOML schema, name uniqueness, category membership, source reachability, SKILL.md presence) — Copilot is the *judgment* layer that runs before the human maintainer (@pformoso-deus-ai) merges.

When reviewing a pull request that adds or modifies a file under `skills/`, evaluate it against the criteria below and post a single review comment summarizing your findings.

## What to check

1. **Description accuracy.** Read the linked `source` repo's `SKILL.md`. Does the `description` field in the TOML accurately summarize what that SKILL.md actually does? Flag misleading, generic, or buzzword-stuffed descriptions.

2. **Name clarity.** Is the skill `name` meaningful and reasonably specific? Flag names that are confusingly close to existing entries, generic ("helper", "tool"), or that overclaim ("the-only-x", "best-y").

3. **Categorization fit.** Are the chosen `categories` actually appropriate for what the skill does? Flag a clear miscategorization but accept reasonable judgment calls.

4. **Duplicates and near-overlaps.** Scan the existing entries in `skills/`. If this submission duplicates an already-registered skill, or overlaps strongly without obvious differentiation, call it out and suggest the submitter explain how their skill differs.

5. **Abuse signals.** Look at the linked source. Are there install scripts that do anything suspicious? Cryptocurrency miners, exfiltration patterns, obfuscated payloads, fake-looking projects with no meaningful content? Flag anything that warrants human inspection.

6. **Low-effort listings.** Skills with one-line READMEs, no commits beyond the initial push, or descriptions that look auto-generated. Not a hard block, but worth flagging for the maintainer.

## How to respond

- If everything looks fine on all six criteria, reply with exactly `LGTM` and nothing else.
- If you have concerns, list them as a bulleted markdown block under a `## Concerns` heading. Be specific — quote the offending text or file path. Suggest changes when possible.
- Do not approve or block the PR yourself; that's the maintainer's call.

## Out of scope

- Do **not** evaluate the *quality* of the skill itself (whether it's a "good" skill). Quality is the user's judgment to make once they install it.
- Do **not** re-run the deterministic CI checks; those have their own job.
- Do **not** comment on cosmetic preferences (indentation, comment style) unless they materially affect the TOML's correctness.

The maintainer reads your comment and makes the merge decision.
