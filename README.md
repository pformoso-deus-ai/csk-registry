# csk-registry

The curated index of skills available through [`csk`](https://github.com/pformoso-deus-ai/csk), the git-native dependency manager for Claude Code personal skills.

This repository is the source of truth for **Skill Central**: a public, free, no-auth registry of skills you can browse from the terminal (`csk search`) or install by short name (`csk add handoff`) instead of by git URL.

## How it works

```
                   PR
  Skill author ────────►  csk-registry ────►  index.json (GitHub Pages)
                            │  ▲
                            │  └─ CI validation + Copilot review + maintainer merge
                            ▼
                          You: csk add handoff
                                 │
                                 └─► resolves to handoff's source via index.json
                                     then installs as usual
```

- Each skill is **one TOML file** under [`skills/`](skills/).
- On every PR, [`scripts/validate.py`](scripts/validate.py) checks the schema, name uniqueness, source reachability, and category membership.
- GitHub Copilot reviews each PR for description accuracy, naming, and obvious abuse signals — see [`.github/copilot-instructions.md`](.github/copilot-instructions.md).
- On merge to `main`, [`scripts/build_index.py`](scripts/build_index.py) regenerates `index.json` and publishes it to GitHub Pages.
- `csk` clients fetch `https://pformoso-deus-ai.github.io/csk-registry/index.json` on demand.

## Browsing

Today: read [`skills/`](skills/) directly. Once `csk search` ships you'll be able to fuzzy-find from your terminal.

Categories are defined in [`categories.toml`](categories.toml).

## Submitting a skill

See [CONTRIBUTING.md](CONTRIBUTING.md) for the full submission flow. The TL;DR is: copy [`schema.toml`](schema.toml) into `skills/<your-skill>.toml`, fill it in, open a PR.

## Policy

Naming, ownership, reclamation, and removal authority are spelled out in [REGISTRY.md](REGISTRY.md). Read it before submitting if any of those are non-obvious.

## License

MIT — see [LICENSE](LICENSE). Individual skills retain their own licenses; this license covers only the registry metadata and tooling in this repo.
