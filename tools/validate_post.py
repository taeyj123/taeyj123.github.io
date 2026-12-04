#!/usr/bin/env python3
"""Validate a Jekyll Chirpy write-up post before committing/publishing."""

import argparse
import re
import sys
from pathlib import Path

FLAG_PATTERNS = [
    re.compile(r"DH\{(?!(?:REDACTED|\.\.\.|example|flag)\})[^}\s]{4,}\}"),
    re.compile(r"FLAG\{(?!(?:REDACTED|\.\.\.|example|flag)\})[^}\s]{4,}\}", re.IGNORECASE),
    re.compile(r"CTF\{(?!(?:REDACTED|\.\.\.|example|flag)\})[^}\s]{4,}\}", re.IGNORECASE),
]

IMG_REF_PATTERN = re.compile(r"!\[[^\]]*\]\((/assets/[^)]+)\)")
REQUIRED_FRONT_MATTER = ("title:", "date:", "categories:", "tags:")
MAX_IMAGE_BYTES = 1_000_000  # 1 MB


def validate_post(post_path: Path, repo_root: Path) -> tuple[list[str], list[str]]:
    """Return (errors, warnings) for the given markdown post."""
    errors: list[str] = []
    warnings: list[str] = []

    text = post_path.read_text(encoding="utf-8")
    lines = text.splitlines()

    if not lines or lines[0].strip() != "---":
        errors.append("Missing YAML front matter opening '---'.")
        return errors, warnings

    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        errors.append("Missing YAML front matter closing '---'.")
        return errors, warnings

    front_matter = "\n".join(lines[1:end_idx])
    for key in REQUIRED_FRONT_MATTER:
        if key not in front_matter:
            errors.append(f"Front matter missing required field '{key}'.")

    if "+0900" not in front_matter:
        warnings.append("Front matter 'date:' does not specify +0900 timezone.")

    body = "\n".join(lines[end_idx + 1 :])

    # Check for unmasked flags (allowed if masked or wrapped with .flag-spoiler)
    for line_no, line in enumerate(body.splitlines(), start=1):
        if "flag-spoiler" in line:
            continue
        for pat in FLAG_PATTERNS:
            for match in pat.finditer(line):
                errors.append(
                    f"Line {line_no}: Unprotected flag detected (wrap with .flag-spoiler): {match.group(0)}"
                )

    # Check TODO markers
    if "TODO:" in body:
        warnings.append("Draft contains 'TODO:' placeholder text.")

    # Check referenced local assets
    for match in IMG_REF_PATTERN.finditer(body):
        rel_url = match.group(1)
        asset_path = repo_root / rel_url.lstrip("/")
        if not asset_path.is_file():
            errors.append(f"Referenced image not found on disk: {rel_url}")
            continue
        if asset_path.suffix.lower() == ".bmp":
            errors.append(f"Uncompressed BMP image referenced (convert to PNG): {rel_url}")
        if asset_path.stat().st_size > MAX_IMAGE_BYTES:
            size_kb = asset_path.stat().st_size // 1024
            warnings.append(f"Large image ({size_kb} KB > 1000 KB): {rel_url}")

    return errors, warnings


def main():
    parser = argparse.ArgumentParser(description="Validate a Jekyll Chirpy post before publishing.")
    parser.add_argument("post_path", help="Path to the markdown post file")
    args = parser.parse_args()

    post_path = Path(args.post_path).resolve()
    if not post_path.is_file():
        print(f"Error: Post file not found: {post_path}", file=sys.stderr)
        sys.exit(1)

    repo_root = Path(__file__).resolve().parent.parent
    errors, warnings = validate_post(post_path, repo_root)

    for w in warnings:
        print(f"[WARN]  {w}")
    for e in errors:
        print(f"[ERROR] {e}")

    if errors:
        print(f"Validation FAILED ({len(errors)} error(s), {len(warnings)} warning(s)).")
        sys.exit(1)

    print(f"Validation PASSED ({len(warnings)} warning(s)).")


if __name__ == "__main__":
    main()
