#!/usr/bin/env python3
"""Validate Jekyll Chirpy write-up/study posts before committing/publishing."""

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
IFRAME_REF_PATTERN = re.compile(r'<iframe[^>]+src="(/assets/[^"#?]+)')
REQUIRED_FRONT_MATTER = ("title:", "date:", "categories:", "tags:")
MAX_IMAGE_BYTES = 1_000_000  # 1 MB
MOJIBAKE_RUN_PATTERN = re.compile(r"\?{2,}")
BROKEN_WORD_Q_PATTERN = re.compile(r"(?:[가-힣]\?[가-힣a-zA-Z0-9]|[a-zA-Z0-9]\?[가-힣])")
CATEGORIES_PATTERN = re.compile(r"^categories:\s*\[([^\]]+)\]", re.MULTILINE)


def parse_categories(front_matter: str) -> list[str]:
    m = CATEGORIES_PATTERN.search(front_matter)
    if not m:
        return []
    return [c.strip().strip("\"'") for c in m.group(1).split(",") if c.strip()]


def check_category_collisions(posts_dir: Path) -> list[str]:
    """Detect subcategory names shared across different top-level categories."""
    sub_to_parents: dict[str, set[str]] = {}
    for md in sorted(posts_dir.glob("*.md")):
        text = md.read_text(encoding="utf-8", errors="replace")
        m = re.match(r"^---\r?\n(.*?)\r?\n---", text, re.S)
        if not m:
            continue
        cats = parse_categories(m.group(1))
        if len(cats) >= 2:
            parent, sub = cats[0], cats[1]
            sub_to_parents.setdefault(sub, set()).add(parent)

    errors = []
    for sub, parents in sorted(sub_to_parents.items()):
        if len(parents) > 1:
            parent_list = ", ".join(sorted(parents))
            errors.append(
                f"Subcategory '{sub}' is used under multiple top-level categories ({parent_list}), which merges counts in Chirpy."
            )
    return errors


def validate_post(post_path: Path, repo_root: Path) -> tuple[list[str], list[str]]:
    """Return (errors, warnings) for the given markdown post."""
    errors: list[str] = []
    warnings: list[str] = []

    raw = post_path.read_bytes()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        errors.append(f"File is not valid UTF-8: {exc}")
        return errors, warnings

    if "\ufffd" in text:
        errors.append("Unicode replacement character (U+FFFD) found in file.")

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
    in_code_block = False
    for line_no, line in enumerate(body.splitlines(), start=1):
        stripped = line.strip()
        if stripped.startswith("```"):
            in_code_block = not in_code_block
            continue

        if not in_code_block:
            if MOJIBAKE_RUN_PATTERN.search(line) or BROKEN_WORD_Q_PATTERN.search(line):
                errors.append(f"Line {line_no}: Possible corrupted Korean/encoding ('?') detected: {line[:80]}")

        if "flag-spoiler" not in line:
            for pat in FLAG_PATTERNS:
                for match in pat.finditer(line):
                    errors.append(
                        f"Line {line_no}: Unprotected flag detected (wrap with .flag-spoiler): {match.group(0)}"
                    )

    # Check TODO markers
    if "TODO:" in body:
        warnings.append("Draft contains 'TODO:' placeholder text.")

    # Check referenced local image assets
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

    # Check referenced local iframe assets (e.g., PDF embeds)
    for match in IFRAME_REF_PATTERN.finditer(body):
        rel_url = match.group(1)
        asset_path = repo_root / rel_url.lstrip("/")
        if not asset_path.is_file():
            errors.append(f"Referenced embedded file not found on disk: {rel_url}")

    return errors, warnings


def main():
    parser = argparse.ArgumentParser(description="Validate Jekyll Chirpy posts before publishing.")
    parser.add_argument("post_path", nargs="?", help="Path to a markdown post file")
    parser.add_argument("--all", action="store_true", help="Validate all posts in _posts/ and check category collisions")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent

    if args.all:
        posts = sorted((repo_root / "_posts").glob("*.md"))
        total_errors = 0
        total_warnings = 0
        for p in posts:
            errs, warns = validate_post(p, repo_root)
            for w in warns:
                print(f"[WARN]  {p.name}: {w}")
            for e in errs:
                print(f"[ERROR] {p.name}: {e}")
            total_errors += len(errs)
            total_warnings += len(warns)

        cat_errs = check_category_collisions(repo_root / "_posts")
        for e in cat_errs:
            print(f"[ERROR] categories: {e}")
        total_errors += len(cat_errs)

        if total_errors:
            print(f"Validation FAILED across {len(posts)} posts ({total_errors} error(s), {total_warnings} warning(s)).")
            sys.exit(1)
        print(f"All {len(posts)} posts PASSED ({total_warnings} warning(s)).")
        return

    if not args.post_path:
        parser.error("Provide a post_path or pass --all")

    post_path = Path(args.post_path).resolve()
    if not post_path.is_file():
        print(f"Error: Post file not found: {post_path}", file=sys.stderr)
        sys.exit(1)

    errors, warnings = validate_post(post_path, repo_root)
    if post_path.parent.name == "_posts":
        errors.extend(check_category_collisions(post_path.parent))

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
