#!/usr/bin/env python3
"""Build index.json from the registry's TOML files.

`added` and `updated` are derived from git history of each TOML file:
  - added   = author date of the first commit that introduced the file
  - updated = author date of the most recent commit touching the file

Requires git available on PATH and Python 3.11+ for tomllib.
"""
from __future__ import annotations

import json
import subprocess
import sys
import tomllib
from datetime import datetime, timezone
from pathlib import Path


def git_dates(repo: Path, file: Path) -> tuple[str, str]:
    """Return (added, updated) ISO-8601 strings for file's git history."""
    rel = str(file.relative_to(repo)).replace("\\", "/")
    try:
        out = subprocess.run(
            ["git", "log", "--diff-filter=A", "--follow", "--format=%aI", "--", rel],
            cwd=repo, capture_output=True, text=True, check=True,
        ).stdout.strip().splitlines()
        added = out[-1] if out else ""
        out = subprocess.run(
            ["git", "log", "-1", "--format=%aI", "--", rel],
            cwd=repo, capture_output=True, text=True, check=True,
        ).stdout.strip()
        updated = out or added
    except subprocess.CalledProcessError:
        added = ""
        updated = ""
    return added, updated


def main() -> int:
    repo = Path(__file__).resolve().parent.parent
    cats = tomllib.loads((repo / "categories.toml").read_text(encoding="utf-8"))["categories"]

    skills: list[dict] = []
    for f in sorted((repo / "skills").glob("*.toml")):
        data = tomllib.loads(f.read_text(encoding="utf-8"))
        added, updated = git_dates(repo, f)
        data["added"] = added
        data["updated"] = updated
        skills.append(data)

    index = {
        "version": 1,
        "generated": datetime.now(timezone.utc).isoformat(),
        "categories": cats,
        "skills": skills,
    }
    out_path = repo / "index.json"
    out_path.write_text(json.dumps(index, indent=2, sort_keys=False) + "\n", encoding="utf-8")
    print(f"wrote {out_path} with {len(skills)} skill(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
