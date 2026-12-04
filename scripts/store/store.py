#!/usr/bin/env python3
"""Check, assemble and upload the Mac App Store listing. See docs/store/README.md.

    python3 scripts/store/store.py check [--locale en-US] [--text-only]
    python3 scripts/store/store.py generate
    python3 scripts/store/store.py upload --api-key-json PATH [--skip-screenshots] [--dry-run]
"""
from __future__ import annotations

import argparse
import re
import shutil
import struct
import subprocess
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STORE = ROOT / "docs/store"
OUT = ROOT / "build/store/metadata"
LISTING = STORE / "apple-listing.md"
REVIEW_CONTACT = ROOT / "tmp/app-store/review_information"
APP_ID = "app.underpressured.Underpressured"

LOCALES = ["en-US", "de-DE", "es-ES", "fr-FR", "pt-BR", "ja", "zh-Hans", "ar-SA"]

# App Store Connect limits, in characters. None means required but unlimited.
LISTING_FIELDS = {
    "Name": ("name.txt", 30),
    "Subtitle": ("subtitle.txt", 30),
    "Promotional text": ("promotional_text.txt", 170),
    "Description": ("description.txt", 4000),
    "Keywords": ("keywords.txt", 100),
    "What's New": ("release_notes.txt", 4000),
}
METADATA_FIELDS = ["Version", "Copyright", "Primary category", "Secondary category",
                   "Marketing URL", "Support URL", "Privacy policy URL", "Review notes"]

# Caption limits use display width: a full-width (CJK) character counts as 2.
# They are a first filter. The Sketch screenshot is the final check that text fits.
CAPTION_LIMITS = {"headline": 34, "subtitle": 80, "facts": 90}
CAPTION_FIELDS = [f"{n:02} {kind}" for n in range(1, 8) for kind in ("headline", "subtitle")] + ["06 facts"]

MAS_SHOTS = ["01-savings", "02-presets", "03-drop-folder", "04-preset-editor",
             "05-replace-or-export", "06-free-private-native", "07-previews"]
MAS_SIZE = (2880, 1800)
SITE_SHOTS = ["01-empty", "02-preset-web", "03-preset-popover", "04-processing", "05-finished",
              "06-finished-no-previews", "07-missing-output", "08-filter-failed",
              "09-replace-originals", "10-settings-general"]


def parse(path: Path) -> dict[str, str]:
    """Read `## Field` sections. The value is the text up to the next `## ` heading, trimmed."""
    fields: dict[str, str] = {}
    current = None
    lines: list[str] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            if current is not None:
                fields[current] = "\n".join(lines).strip()
            current, lines = line[3:].strip(), []
        elif current is not None:
            lines.append(line)
    if current is not None:
        fields[current] = "\n".join(lines).strip()
    return fields


def width(text: str) -> int:
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in text)


def png_size(path: Path) -> tuple[int, int] | None:
    with path.open("rb") as handle:
        header = handle.read(24)
    if header[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", header[16:24])


def check_locale(locale: str, text_only: bool) -> list[str]:
    errors: list[str] = []
    folder = STORE / locale
    listing_path, captions_path = folder / "listing.md", folder / "captions.md"
    if not listing_path.exists():
        return [f"{locale}: missing {listing_path.relative_to(ROOT)}"]
    listing = parse(listing_path)
    for field, (_, limit) in LISTING_FIELDS.items():
        value = listing.get(field, "")
        if not value or "TODO" in value:
            errors.append(f"{locale}: {field} is empty or has TODO")
        elif limit and len(value) > limit:
            errors.append(f"{locale}: {field} has {len(value)} characters, limit {limit}")
    for field in set(listing) - set(LISTING_FIELDS):
        errors.append(f"{locale}: unknown listing field '{field}'")
    keywords = listing.get("Keywords", "")
    if ", " in keywords or "\n" in keywords:
        errors.append(f"{locale}: write keywords on one line, separated by commas with no spaces")
    words = [k.strip().lower() for k in keywords.split(",") if k.strip()]
    if len(words) != len(set(words)):
        errors.append(f"{locale}: keywords repeat a word")
    if "underpressured" in words:
        errors.append(f"{locale}: keywords repeat the app name")

    if not captions_path.exists():
        errors.append(f"{locale}: missing {captions_path.relative_to(ROOT)}")
    else:
        captions = parse(captions_path)
        for field in CAPTION_FIELDS:
            value = captions.get(field, "")
            limit = CAPTION_LIMITS[field.split()[1]]
            if not value or "TODO" in value:
                errors.append(f"{locale}: caption '{field}' is empty or has TODO")
            elif width(value) > limit:
                errors.append(f"{locale}: caption '{field}' is {width(value)} wide, limit {limit}")
        for field in set(captions) - set(CAPTION_FIELDS):
            errors.append(f"{locale}: unknown caption field '{field}'")

    if text_only:
        return errors
    shots = STORE / "screenshots" / locale
    found = sorted(p.stem for p in shots.glob("*.png")) if shots.exists() else []
    if found != MAS_SHOTS:
        errors.append(f"{locale}: screenshots/{locale}/ must hold exactly {', '.join(MAS_SHOTS)} (found {', '.join(found) or 'none'})")
    for name in found:
        size = png_size(shots / f"{name}.png")
        if size != MAS_SIZE:
            errors.append(f"{locale}: screenshots/{locale}/{name}.png is {size}, must be {MAS_SIZE[0]}x{MAS_SIZE[1]}")
    for appearance in ("light", "dark"):
        site = STORE / "site" / locale / appearance
        for name in SITE_SHOTS:
            if not (site / f"{name}.png").exists():
                errors.append(f"{locale}: missing site/{locale}/{appearance}/{name}.png")
    return errors


def check(locales: list[str], text_only: bool) -> int:
    errors: list[str] = []
    metadata = parse(STORE / "metadata.md")
    for field in METADATA_FIELDS:
        if not metadata.get(field):
            errors.append(f"metadata.md: {field} is empty")
    if len(metadata.get("Review notes", "")) > 4000:
        errors.append("metadata.md: Review notes exceed 4000 characters")
    for locale in locales:
        errors += check_locale(locale, text_only)
    if not text_only and set(locales) == set(LOCALES):
        expected = render_listing()
        if not LISTING.exists() or LISTING.read_text(encoding="utf-8") != expected:
            errors.append("apple-listing.md is out of date. Run: python3 scripts/store/store.py generate")
    for error in errors:
        print(f"✗ {error}")
    print(f"{'✓' if not errors else '✗'} {len(locales)} locale(s) checked, {len(errors)} problem(s).")
    return 1 if errors else 0


def render_listing() -> str:
    metadata = parse(STORE / "metadata.md")
    out = ["<!-- Generated by scripts/store/store.py generate. Edit docs/store/<locale>/listing.md instead. -->",
           "", f"# App Store listing, version {metadata['Version']}", ""]
    for locale in LOCALES:
        path = STORE / locale / "listing.md"
        if not path.exists():
            continue
        listing = parse(path)
        out += [f"## {locale}", ""]
        for field, (_, limit) in LISTING_FIELDS.items():
            value = listing.get(field, "")
            count = f"{len(value)} of {limit} characters" if limit else f"{len(value)} characters"
            out += [f"### {field}", "", count, "", "```text", value, "```", ""]
    return "\n".join(out).rstrip() + "\n"


def generate() -> int:
    LISTING.write_text(render_listing(), encoding="utf-8")
    shutil.rmtree(OUT, ignore_errors=True)
    metadata = parse(STORE / "metadata.md")
    OUT.mkdir(parents=True)
    (OUT / "copyright.txt").write_text(metadata["Copyright"] + "\n")
    (OUT / "primary_category.txt").write_text(metadata["Primary category"] + "\n")
    (OUT / "secondary_category.txt").write_text(metadata["Secondary category"] + "\n")
    for locale in LOCALES:
        path = STORE / locale / "listing.md"
        if not path.exists():
            continue
        listing = parse(path)
        target = OUT / locale
        target.mkdir()
        for field, (filename, _) in LISTING_FIELDS.items():
            (target / filename).write_text(listing.get(field, "") + "\n", encoding="utf-8")
        (target / "marketing_url.txt").write_text(metadata["Marketing URL"] + "\n")
        (target / "support_url.txt").write_text(metadata["Support URL"] + "\n")
        (target / "privacy_url.txt").write_text(metadata["Privacy policy URL"] + "\n")
    review = OUT / "review_information"
    review.mkdir()
    (review / "notes.txt").write_text(metadata["Review notes"] + "\n", encoding="utf-8")
    # Contact details are private. They stay in the ignored tmp/ folder and are copied only here.
    if REVIEW_CONTACT.exists():
        for name in ("first_name", "last_name", "phone_number", "email_address", "demo_user", "demo_password"):
            source = REVIEW_CONTACT / f"{name}.txt"
            if source.exists():
                shutil.copy2(source, review / source.name)
    else:
        print(f"note: {REVIEW_CONTACT.relative_to(ROOT)} is missing, so review contact fields are left out")
    print(f"Wrote {LISTING.relative_to(ROOT)} and {OUT.relative_to(ROOT)}/")
    return 0


def upload(api_key_json: Path, skip_screenshots: bool, dry_run: bool) -> int:
    if check(LOCALES, text_only=skip_screenshots):
        print("Fix the problems above before you upload.")
        return 1
    generate()
    version = parse(STORE / "metadata.md")["Version"]
    command = [
        "fastlane", "deliver",
        "--platform", "osx",
        "--app_identifier", APP_ID,
        "--app_version", version,
        "--api_key_path", str(api_key_json),
        "--metadata_path", str(OUT),
        "--screenshots_path", str(STORE / "screenshots"),
        "--skip_binary_upload", "true",
        "--skip_app_version_update", "false",
        "--overwrite_screenshots", "true",
        "--skip_screenshots", str(skip_screenshots).lower(),
        "--submit_for_review", "false",
        "--automatic_release", "false",
        "--run_precheck_before_submit", "false",
        "--force", "true",
    ]
    print(" ".join(command))
    if dry_run:
        print("Dry run: nothing was uploaded.")
        return 0
    return subprocess.call(command, cwd=ROOT)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    check_parser = sub.add_parser("check", help="Check text limits, captions and screenshots.")
    check_parser.add_argument("--locale", choices=LOCALES, action="append")
    check_parser.add_argument("--text-only", action="store_true", help="Skip the screenshot checks.")
    sub.add_parser("generate", help="Write apple-listing.md and the fastlane metadata folder.")
    upload_parser = sub.add_parser("upload", help="Upload text and screenshots with fastlane deliver.")
    upload_parser.add_argument("--api-key-json", type=Path, required=True,
                               help="fastlane App Store Connect API key JSON (key_id, issuer_id, key).")
    upload_parser.add_argument("--skip-screenshots", action="store_true")
    upload_parser.add_argument("--dry-run", action="store_true", help="Print the fastlane command only.")
    args = parser.parse_args()
    if args.command == "check":
        return check(args.locale or LOCALES, args.text_only)
    if args.command == "generate":
        return generate()
    return upload(args.api_key_json, args.skip_screenshots, args.dry_run)


if __name__ == "__main__":
    sys.exit(main())
