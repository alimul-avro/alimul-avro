#!/usr/bin/env python3
"""Static validator for the alimul-avro GitHub profile repository."""

from __future__ import annotations

import pathlib
import re
import sys
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
TEXT_SUFFIXES = {".md", ".yml", ".yaml", ".py", ".svg", ".gitattributes", ".gitignore"}


def check_svg_files() -> list[str]:
    errors: list[str] = []
    assets_dir = ROOT / "assets"
    if not assets_dir.is_dir():
        return ["Missing assets/ directory"]
    svgs = sorted(assets_dir.glob("*.svg"))
    if not svgs:
        return ["No SVG files found in assets/"]
    for svg in svgs:
        try:
            tree = ET.parse(svg)
            root = tree.getroot()
            if not root.tag.endswith("svg"):
                errors.append(f"{svg.relative_to(ROOT)}: root tag is not <svg>")
            if "viewBox" not in root.attrib:
                errors.append(f"{svg.relative_to(ROOT)}: missing viewBox attribute")
        except ET.ParseError as exc:
            errors.append(f"{svg.relative_to(ROOT)}: invalid XML ({exc})")
    return errors


def check_readme() -> list[str]:
    errors: list[str] = []
    readme = ROOT / "README.md"
    if not readme.is_file():
        return ["Missing README.md"]
    text = readme.read_text(encoding="utf-8")
    if "{{" in text:
        errors.append("README.md: a template placeholder was not filled in")

    # Check relative file paths in src="..." / srcset="..." / href="..."
    for attr, val in re.findall(r'\b(src|srcset|href)="([^"]+)"', text):
        if val.startswith(("http://", "https://", "mailto:", "#")):
            continue
        target = ROOT / val.split("#", 1)[0].split("?", 1)[0]
        if not target.exists():
            errors.append(f"README.md: broken relative {attr} target: {val}")

    # Check relative Markdown links [label](path)
    for target_raw in re.findall(r'\[[^\]]+\]\(([^)]+)\)', text):
        if target_raw.startswith(("http://", "https://", "mailto:", "#")):
            continue
        target = ROOT / target_raw.split("#", 1)[0].split("?", 1)[0]
        if not target.exists():
            errors.append(f"README.md: broken relative Markdown link: {target_raw}")

    # Check every <img> (except spacer imgs with explicit width only) has alt text
    for img_tag in re.findall(r"<img\b[^>]*>", text):
        if re.search(r'\bwidth="12"\s*/?>', img_tag) and "src=" not in img_tag:
            continue
        if 'alt="' not in img_tag:
            errors.append(f"README.md: <img> missing alt attribute: {img_tag[:80]}")

    return errors


def check_line_endings() -> list[str]:
    errors: list[str] = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or ".git" in path.parts:
            continue
        if path.suffix in TEXT_SUFFIXES or path.name in TEXT_SUFFIXES:
            raw = path.read_bytes()
            if raw.startswith(b"\xef\xbb\xbf"):
                errors.append(f"{path.relative_to(ROOT)}: contains UTF-8 BOM")
            if b"\r\n" in raw:
                errors.append(f"{path.relative_to(ROOT)}: contains CRLF line endings")
    return errors


def main() -> int:
    errors = []
    errors.extend(check_svg_files())
    errors.extend(check_readme())
    errors.extend(check_line_endings())
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1
    print("OK: profile SVGs, README links/alt attributes, and LF hygiene all pass.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
