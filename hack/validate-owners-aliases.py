#!/usr/bin/env python3
"""Validate that OWNERS_ALIASES is parseable YAML with the expected shape."""

import sys
from pathlib import Path

import yaml

OWNERS_ALIASES = "OWNERS_ALIASES"


def main() -> int:
    path = Path(OWNERS_ALIASES)
    if not path.is_file():
        print(f"ERROR: {OWNERS_ALIASES} not found", file=sys.stderr)
        return 1

    try:
        with path.open(encoding="utf-8") as f:
            data = yaml.safe_load(f)
    except yaml.YAMLError as err:
        print(f"ERROR: {OWNERS_ALIASES} is not valid YAML: {err}", file=sys.stderr)
        return 1

    errors = []

    if not isinstance(data, dict):
        errors.append("top-level document must be a mapping")
    else:
        aliases = data.get("aliases")
        if aliases is None:
            errors.append("missing required top-level key 'aliases'")
        elif not isinstance(aliases, dict):
            errors.append("'aliases' must be a mapping of alias name -> list of users")
        else:
            for name, members in aliases.items():
                if not isinstance(name, str) or not name.strip():
                    errors.append(f"alias name must be a non-empty string: {name!r}")
                    continue
                if not isinstance(members, list):
                    errors.append(f"alias {name!r}: value must be a list of usernames")
                    continue
                seen = set()
                for member in members:
                    if not isinstance(member, str) or not member.strip():
                        errors.append(
                            f"alias {name!r}: members must be non-empty strings, got {member!r}"
                        )
                        continue
                    if member in seen:
                        errors.append(f"alias {name!r}: duplicate member {member!r}")
                    seen.add(member)

    if errors:
        print(f"{OWNERS_ALIASES} validation errors:")
        for err in errors:
            print(f"  {err}")
        return 1

    print(f"{OWNERS_ALIASES} is valid.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
