#!/usr/bin/env python3
"""Validate required PitchCraft AI files and README links."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = [
    "SKILL.md",
    "README.md",
    "references/pitch-narrative-and-deck-structures.md",
    "references/slide-writing-and-visual-design.md",
    "references/evidence-metrics-and-delivery.md",
    "LICENSE",
]
errors = []

for relative in REQUIRED:
    if not (ROOT / relative).is_file():
        errors.append(f"Missing required file: {relative}")

skill_path = ROOT / "SKILL.md"
if skill_path.is_file():
    content = skill_path.read_text(encoding="utf-8")
    match = re.match(r"^---\s*\n(.*?)\n---\s*(?:\n|$)", content, re.S)
    if not match:
        errors.append("SKILL.md must begin with YAML frontmatter.")
    else:
        frontmatter = match.group(1)
        name = re.search(r"^name:\s*['\"]?([^\n'\"#]+)", frontmatter, re.M)
        description = re.search(r"^description:\s*(.+)$", frontmatter, re.M)
        if not name or name.group(1).strip() != "pitchcraft-ai-skill":
            errors.append("Frontmatter name must be pitchcraft-ai-skill.")
        if not description or not description.group(1).strip():
            errors.append("Frontmatter description must be non-empty.")
        elif len(description.group(1).strip()) > 1024:
            errors.append("Frontmatter description must be at most 1024 characters.")

readme_path = ROOT / "README.md"
if readme_path.is_file():
    readme = readme_path.read_text(encoding="utf-8")
    if not re.search(r"^#\s+\S", readme, re.M):
        errors.append("README.md must contain a top-level heading.")
    for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", readme):
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        local_target = target.split("#", 1)[0].split("?", 1)[0]
        if local_target and not (ROOT / local_target).exists():
            errors.append(f"README link does not resolve: {target}")

if errors:
    print("PitchCraft AI validation failed:")
    for error in errors:
        print(f"- {error}")
    sys.exit(1)

print("PitchCraft AI validation passed.")
