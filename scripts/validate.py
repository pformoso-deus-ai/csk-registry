#!/usr/bin/env python3
"""Validate every skill TOML in skills/ against the registry schema.

Run from the registry root (or with the repo root reachable via __file__'s
parent.parent). Exits non-zero on any error.

Requires Python 3.11+ for tomllib.
"""
from __future__ import annotations

import re
import sys
import tomllib
import urllib.error
import urllib.request
from pathlib import Path

# Common SPDX license ids. If a license you need is missing, open a PR adding
# it here — kept short on purpose so we catch obvious typos like "Mit".
SPDX_LICENSES: set[str] = {
    "MIT",
    "Apache-2.0",
    "BSD-2-Clause",
    "BSD-3-Clause",
    "BSD-4-Clause",
    "ISC",
    "MPL-2.0",
    "GPL-2.0-only",
    "GPL-2.0-or-later",
    "GPL-3.0-only",
    "GPL-3.0-or-later",
    "LGPL-2.1-only",
    "LGPL-2.1-or-later",
    "LGPL-3.0-only",
    "LGPL-3.0-or-later",
    "AGPL-3.0-only",
    "AGPL-3.0-or-later",
    "Unlicense",
    "CC0-1.0",
    "Zlib",
    "Artistic-2.0",
    "EPL-2.0",
}

NAME_RE = re.compile(r"^[a-z0-9]([a-z0-9-]*[a-z0-9])?$")
DOUBLE_HYPHEN = re.compile(r"--")
MAX_NAME = 40
MIN_NAME = 2
MAX_DESC = 140

REQUIRED = ("name", "description", "source", "license", "maintainer", "categories")


def load_categories(root: Path) -> set[str]:
    data = tomllib.loads((root / "categories.toml").read_text(encoding="utf-8"))
    return set(data["categories"].keys())


def head_ok(url: str, timeout: float = 10.0) -> tuple[bool, str]:
    """Return (ok, detail). We follow redirects via urllib's default handler."""
    try:
        req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "csk-registry-validator"})
        resp = urllib.request.urlopen(req, timeout=timeout)
        return resp.status < 400, f"HTTP {resp.status}"
    except urllib.error.HTTPError as e:
        # Many GitHub repos return 200 on GET but reject HEAD; fall back.
        if e.code in (403, 405):
            try:
                req = urllib.request.Request(url, method="GET", headers={"User-Agent": "csk-registry-validator"})
                resp = urllib.request.urlopen(req, timeout=timeout)
                return resp.status < 400, f"HTTP {resp.status} (GET fallback)"
            except Exception as e2:
                return False, f"GET fallback failed: {e2}"
        return False, f"HTTP {e.code}"
    except Exception as e:
        return False, f"{e}"


def skillmd_url_for_github(source: str, subdir: str | None, ref: str) -> str | None:
    """If source is a github.com URL, return the raw URL of its SKILL.md."""
    m = re.match(r"^https?://github\.com/([^/]+)/([^/]+?)(?:\.git)?/?$", source)
    if not m:
        return None
    owner, repo = m.group(1), m.group(2)
    path = "SKILL.md" if not subdir else f"{subdir.strip('/')}/SKILL.md"
    return f"https://raw.githubusercontent.com/{owner}/{repo}/{ref}/{path}"


def validate_one(path: Path, allowed_categories: set[str], names_seen: dict[str, Path]) -> list[str]:
    errs: list[str] = []
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as e:
        return [f"{path}: TOML parse error: {e}"]

    # Required fields
    for field in REQUIRED:
        if field not in data or data[field] in (None, "", []):
            errs.append(f"{path}: missing required field {field!r}")

    name = data.get("name", "")
    if isinstance(name, str):
        if not (MIN_NAME <= len(name) <= MAX_NAME):
            errs.append(f"{path}: name length {len(name)} out of [{MIN_NAME}, {MAX_NAME}]")
        if not NAME_RE.match(name):
            errs.append(f"{path}: name {name!r} must match {NAME_RE.pattern}")
        if DOUBLE_HYPHEN.search(name):
            errs.append(f"{path}: name contains '--'")
        if name != path.stem:
            errs.append(f"{path}: filename stem {path.stem!r} must match name field {name!r}")
        # Cross-file uniqueness (we collected names_seen before iterating).
        first = names_seen.get(name)
        if first is not None and first != path:
            errs.append(f"{path}: name {name!r} already used by {first}")

    desc = data.get("description", "")
    if isinstance(desc, str) and len(desc) > MAX_DESC:
        errs.append(f"{path}: description must be ≤{MAX_DESC} chars (got {len(desc)})")

    source = data.get("source", "")
    if isinstance(source, str) and source and not source.startswith(("http://", "https://", "git@")):
        errs.append(f"{path}: source must be a git URL (http(s) or ssh)")

    lic = data.get("license", "")
    if lic and lic not in SPDX_LICENSES:
        errs.append(f"{path}: license {lic!r} not in known SPDX list (extend scripts/validate.py if legitimate)")

    cats = data.get("categories", []) or []
    if not isinstance(cats, list) or not cats:
        errs.append(f"{path}: at least one category required")
    else:
        for c in cats:
            if c not in allowed_categories:
                errs.append(f"{path}: category {c!r} not in categories.toml")

    # Source reachability + SKILL.md presence (best-effort, network).
    if source.startswith(("http://", "https://")):
        ok, detail = head_ok(source)
        if not ok:
            errs.append(f"{path}: source unreachable ({detail})")
        ref = data.get("default_ref") or "main"
        skill_url = skillmd_url_for_github(source, data.get("subdir"), ref)
        if skill_url:
            ok, detail = head_ok(skill_url)
            if not ok:
                errs.append(f"{path}: SKILL.md not reachable at {skill_url} ({detail})")

    return errs


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    skills_dir = root / "skills"
    if not skills_dir.is_dir():
        print("no skills/ directory", file=sys.stderr)
        return 1

    allowed = load_categories(root)
    files = sorted(skills_dir.glob("*.toml"))

    # First pass: collect names → first file (for duplicate detection).
    names_seen: dict[str, Path] = {}
    for f in files:
        try:
            data = tomllib.loads(f.read_text(encoding="utf-8"))
            n = data.get("name")
            if isinstance(n, str) and n and n not in names_seen:
                names_seen[n] = f
        except Exception:
            pass

    errors: list[str] = []
    for f in files:
        errors.extend(validate_one(f, allowed, names_seen))

    if errors:
        for e in errors:
            print(e, file=sys.stderr)
        print(f"\n{len(errors)} error(s) across {len(files)} file(s)", file=sys.stderr)
        return 1

    print(f"validated {len(files)} skill(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
