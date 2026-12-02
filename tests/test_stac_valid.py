#!/usr/bin/env python3
"""STAC validity, via stac-check.

Validates every STAC object under the published directory against the official
STAC 1.1.0 schemas. This answers a different question from rashid: stac-check
asks whether the JSON is valid STAC, rashid asks whether the catalog conforms
to Portolan. A catalog can pass one and fail the other, so both run.

Two notes on how this is wired:

- Per-file, with recursive=False. A recursive run trips over relative links in
  a directory tree, and per-file gives a usable error anyway.
- Best-practice notes print as warnings and never fail the build. Some of them
  contradict Portolan on purpose: stac-check recommends a rel:'self' link,
  which Portolan forbids, because a static catalog that hardcodes its own
  location cannot be mirrored or moved. rashid is the gate; this is advisory.

## The exemption that used to live here

Up to stac-check 1.x, one failure was exempted. stac-validator hardcoded the
JSON Schema 2020-12 dialect and ignored the $schema a schema declares. The
Portolan profile schema declares draft-07 and uses the draft-07 tuple form of
`items` in `valid_bbox`, so the library handed a list to code expecting an
object and raised `'list' object has no attribute 'get'`. The exemption carried
its own expiry: the gate failed once the crash STOPPED happening, so the
workaround could not outlive the bug.

The expiry fired on stac-check 2.0.0, which replaced stac-validator with a
single validation engine (upstream PR 171) and no longer raises on the profile
schema. All 53 objects that declare the profile now validate on their own, so
the exemption and its expiry check are gone. Tracked upstream at
https://github.com/stac-utils/stac-check/issues/159.

CI installs stac-check unpinned on purpose, which is what made that expiry
work, and keeps this gate on each new release.

Fails when stac-check is absent. A skip reports a green run for objects
that no validator read. The failure message gives the install command.

Run: python3 tests/test_stac_valid.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from publish import load_config  # noqa: E402

INSTALL = "python -m pip install stac-check"


def fail(message: str) -> None:
    """Report the problem, name the fix, and exit non-zero."""
    print(f"error  {message}")
    print(f"       install stac-check with: {INSTALL}")
    raise SystemExit(1)


# No version floor, and no pin. The conformance gate takes a rashid floor
# because it asserts named rules. This gate asserts no stac-check rule, so it
# takes whatever release CI resolves. That is how the dialect-crash exemption
# expired on stac-check 2.0.0 instead of outliving its bug.
try:
    from stac_check.lint import Linter
except ImportError:
    fail("stac-check is not installed, so this gate checks nothing")

config = load_config()
BASE = ROOT / config["publish_dir"]

STAC_TYPES = {"Catalog", "Collection", "Feature"}

errors: list[str] = []
checked = 0

for path in sorted(BASE.rglob("*.json")):
    rel = path.relative_to(BASE)
    if any(part.startswith(".") for part in rel.parts):
        continue
    if path.name.endswith(".style.json") or "styles" in path.parts:
        continue
    try:
        doc = json.loads(path.read_text())
    except json.JSONDecodeError as exc:
        errors.append(f"{rel}: invalid JSON ({exc})")
        continue
    if not isinstance(doc, dict) or doc.get("type") not in STAC_TYPES:
        continue

    checked += 1

    linter = Linter(str(path), recursive=False)
    if not linter.valid_stac:
        errors.append(f"{rel}: {linter.error_msg}")
        continue
    for note in linter.best_practices_msg[1:]:
        if note.strip():
            print(f"note   {rel}: {note.strip()}")

if errors:
    print("\n".join(f"error  {e}" for e in errors))
    raise SystemExit(1)
print(f"OK: {checked} STAC object(s) valid")
