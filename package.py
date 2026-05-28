#!/usr/bin/env python3
"""
Package a skill folder into a .skill file.

A .skill file is just a zip of the skill folder, with the skill's directory name
as the top-level entry. This script validates the SKILL.md frontmatter first.

Usage:
    python3 package.py <path-to-skill-folder>

Example:
    python3 package.py "/Users/nishins/Documents/Claude skill/bc"
    → produces "/Users/nishins/Documents/Claude skill/bc.skill"
"""
import os
import re
import sys
import zipfile
from pathlib import Path
from typing import Optional

try:
    import yaml
except ImportError:
    print("❌ Missing pyyaml. Install with: python3 -m pip install --user pyyaml")
    sys.exit(1)

MAX_DESCRIPTION = 1024


def validate(skill_dir: Path) -> dict:
    """Validate the skill and return its parsed frontmatter."""
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        raise SystemExit(f"❌ No SKILL.md found in {skill_dir}")

    text = skill_md.read_text()
    match = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    if not match:
        raise SystemExit("❌ SKILL.md has no YAML frontmatter (expected --- ... ---)")

    try:
        meta = yaml.safe_load(match.group(1))
    except yaml.YAMLError as e:
        raise SystemExit(f"❌ Invalid YAML in frontmatter: {e}")

    if not isinstance(meta, dict):
        raise SystemExit("❌ Frontmatter must be a YAML mapping")

    for required in ("name", "description"):
        if required not in meta:
            raise SystemExit(f"❌ Frontmatter missing required field: {required}")

    desc_len = len(meta["description"])
    if desc_len > MAX_DESCRIPTION:
        raise SystemExit(
            f"❌ Description is too long ({desc_len} characters). "
            f"Maximum is {MAX_DESCRIPTION}."
        )

    if not re.match(r"^[a-z0-9_-]+$", meta["name"]):
        raise SystemExit(
            f"❌ Invalid name '{meta['name']}'. Use lowercase letters, digits, hyphens, underscores."
        )

    print(f"✅ Skill '{meta['name']}' is valid (description {desc_len}/{MAX_DESCRIPTION} chars)")
    return meta


def package(skill_dir: Path, output_dir: Optional[Path] = None) -> Path:
    meta = validate(skill_dir)
    name = meta["name"]
    output_dir = output_dir or skill_dir.parent
    output_path = output_dir / f"{name}.skill"

    if output_path.exists():
        output_path.unlink()

    files_added = []
    with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(skill_dir.rglob("*")):
            if path.is_file():
                # Skip junk
                if any(part.startswith(".") for part in path.relative_to(skill_dir).parts):
                    continue
                if path.name in {".DS_Store"}:
                    continue
                # Top-level in zip is the skill folder name, not the source dir name
                arcname = Path(name) / path.relative_to(skill_dir)
                zf.write(path, arcname)
                files_added.append(str(arcname))

    print(f"📦 Packaged {len(files_added)} files:")
    for f in files_added:
        print(f"   • {f}")
    print(f"\n✅ Wrote {output_path}")
    return output_path


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    skill_dir = Path(sys.argv[1]).expanduser().resolve()
    if not skill_dir.is_dir():
        raise SystemExit(f"❌ Not a directory: {skill_dir}")
    package(skill_dir)


if __name__ == "__main__":
    main()
