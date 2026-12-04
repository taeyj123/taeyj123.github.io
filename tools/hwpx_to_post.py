#!/usr/bin/env python3
"""Convert a Y-CERT .hwpx write-up into a Jekyll Chirpy draft markdown and optimized PNG assets."""

import argparse
import io
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from datetime import datetime, timezone, timedelta
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    Image = None


KST = timezone(timedelta(hours=9))


def extract_paragraph(p_elem):
    """Extract plain text and image placeholders from an HWPX <p> element."""
    parts = []
    for sub in p_elem.iter():
        tag = sub.tag.split("}")[-1]
        if tag == "t" and sub.text:
            parts.append(sub.text)
        elif tag == "img":
            ref = sub.attrib.get("binaryItemIDRef", "unknown")
            parts.append(f"[IMG:{ref}]")
    return "".join(parts).strip()


def parse_section_lines(section_xml: bytes) -> list[str]:
    """Parse section0.xml into ordered text/image lines."""
    root = ET.fromstring(section_xml)
    lines = []

    def walk(elem):
        tag = elem.tag.split("}")[-1]
        if tag == "p":
            line = extract_paragraph(elem)
            if line:
                lines.append(line)
        else:
            for child in elem:
                walk(child)

    walk(root)
    return lines


def extract_images(zf: zipfile.ZipFile, out_img_dir: Path, keep_cover: bool = False) -> dict[str, str]:
    """Extract BinData images to out_img_dir, converting BMP to PNG.

    Returns a mapping from binaryItemIDRef (stem, e.g. 'image2') to output filename.
    """
    out_img_dir.mkdir(parents=True, exist_ok=True)
    mapping: dict[str, str] = {}

    for name in sorted(zf.namelist()):
        if not name.startswith("BinData/"):
            continue
        base = os.path.basename(name)
        stem, ext = os.path.splitext(base)

        # Y-CERT HWPX template puts the club logo as image1.JPG on the cover page.
        if not keep_cover and stem == "image1":
            continue

        data = zf.read(name)
        if ext.upper() == ".BMP" and Image is not None:
            img = Image.open(io.BytesIO(data))
            out_name = f"{stem}.png"
            img.save(out_img_dir / out_name, format="PNG", optimize=True)
        else:
            out_name = f"{stem}{ext.lower()}"
            (out_img_dir / out_name).write_bytes(data)

        mapping[stem] = out_name

    return mapping


def render_markdown(
    lines: list[str],
    img_map: dict[str, str],
    slug: str,
    title: str,
    date_str: str,
    category: str,
    tags: list[str],
) -> str:
    """Render extracted lines into a Jekyll Chirpy draft markdown document."""
    tags_yaml = ", ".join(tags)
    header = [
        "---",
        f'title: "{title}"',
        f"date: {date_str}",
        f"categories: [CTF/Wargame, {category}]",
        f"tags: [{tags_yaml}]",
        "toc: true",
        "---",
        "",
        "> TODO: 문제 핵심 한 줄 요약을 작성하고, 본문의 코드/플래그 마스킹을 정리하세요.",
        "{: .prompt-info }",
        "",
        "## 원문 추출 내용 (초안)",
        "",
    ]

    img_pattern = re.compile(r"\[IMG:([^\]]+)\]")
    body = []
    for line in lines:
        def replace_img(match):
            ref = match.group(1)
            if ref in img_map:
                return f"\n![{ref}](/assets/img/posts/{slug}/{img_map[ref]})\n"
            return ""

        converted = img_pattern.sub(replace_img, line).strip()
        if converted:
            body.append(converted)
            body.append("")

    return "\n".join(header + body)


def main():
    parser = argparse.ArgumentParser(description="Convert .hwpx write-up to Jekyll Chirpy draft.")
    parser.add_argument("hwpx_path", help="Path to the source .hwpx file")
    parser.add_argument("--slug", required=True, help="URL/asset slug (e.g., dreamhack-cube-writeup)")
    parser.add_argument("--title", default="", help="Post title (defaults to [Dreamhack] <slug> Write-Up)")
    parser.add_argument("--category", default="System Hacking", help="Subcategory under CTF/Wargame")
    parser.add_argument("--tags", default="dreamhack,writeup", help="Comma-separated tags")
    parser.add_argument("--keep-cover", action="store_true", help="Keep image1 cover logo")
    parser.add_argument("--out-dir", default="_drafts", help="Output directory for markdown (default: _drafts)")
    args = parser.parse_args()

    hwpx_file = Path(args.hwpx_path)
    if not hwpx_file.is_file():
        print(f"Error: HWPX file not found: {hwpx_file}", file=sys.stderr)
        sys.exit(1)

    repo_root = Path(__file__).resolve().parent.parent
    now = datetime.now(KST)
    date_prefix = now.strftime("%Y-%m-%d")
    date_full = now.strftime("%Y-%m-%d %H:%M:%S +0900")

    title = args.title or f"[Dreamhack] {args.slug} Write-Up"
    tags = [t.strip().lower() for t in args.tags.split(",") if t.strip()]

    out_img_dir = repo_root / "assets" / "img" / "posts" / args.slug
    out_md_dir = repo_root / args.out_dir
    out_md_dir.mkdir(parents=True, exist_ok=True)
    out_md_path = out_md_dir / f"{date_prefix}-{args.slug}.md"

    with zipfile.ZipFile(hwpx_file, "r") as zf:
        section_xml = zf.read("Contents/section0.xml")
        lines = parse_section_lines(section_xml)
        img_map = extract_images(zf, out_img_dir, keep_cover=args.keep_cover)

    md_content = render_markdown(lines, img_map, args.slug, title, date_full, args.category, tags)
    out_md_path.write_text(md_content, encoding="utf-8")

    print(f"Draft created : {out_md_path}")
    print(f"Images saved  : {out_img_dir} ({len(img_map)} files)")


if __name__ == "__main__":
    main()
