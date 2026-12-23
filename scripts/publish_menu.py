#!/usr/bin/env python3
"""Prepare a full dinner-menu edition from reviewed photo transcription (JSON).
The current menu remains live until an approved commit is deployed.
Run without --apply for a dry run; --apply archives and replaces source data.
Rebuild with scripts/build.py afterwards. Cheap Date Night is independent.
"""
import argparse
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(path)


def validate(value):
    sections = value if isinstance(value, list) else value.get("sections") if isinstance(value, dict) else None
    if not isinstance(sections, list) or not sections:
        raise ValueError("Expected a nonempty list of menu sections")
    seen_sections = set()
    seen_items = set()
    for section in sections:
        if not isinstance(section, dict):
            raise ValueError("Invalid section")
        title = section.get("title")
        if not isinstance(title, str) or not title.strip() or title.strip().casefold() in seen_sections:
            raise ValueError("Missing or duplicate section title")
        seen_sections.add(title.strip().casefold())
        items = section.get("items")
        if not isinstance(items, list) or not items:
            raise ValueError(f"Empty section: {title}")
        for item in items:
            if not isinstance(item, dict):
                raise ValueError("Invalid menu item")
            for field in ("name", "price", "description"):
                if not isinstance(item.get(field), str) or not item[field].strip():
                    raise ValueError(f"Missing {field} in {title}")
            key = re.sub(r"\s*\(v\)|\*", "", item["name"]).strip().casefold()
            if not key or key in seen_items:
                raise ValueError(f"Duplicate dish: {item['name']}")
            seen_items.add(key)
            if not re.fullmatch(r"\$\d+(?:\.\d{1,2})?(?:[ ]+[\w-]+)?(?:[ ]*/[ ]*\$\d+(?:\.\d{1,2})?(?:[ ]+[\w-]+)?)*", item["price"]):
                raise ValueError(f"Invalid price: {item['name']}: {item['price']}")
    required = {"starters & salads", "entrées", "sides"}
    if not required.issubset(seen_sections):
        raise ValueError("Full menu requires Starters & Salads, Entrées and Sides; use a reviewed item edit for partial menus")
    return sections


def prepare(incoming, captured_on, apply=False, data=DATA):
    day = date.fromisoformat(captured_on).isoformat()
    new = validate(incoming)
    current_path = data / "menu.json"
    current = read(current_path)
    current = current if isinstance(current, list) else current["sections"]
    if new == current:
        return "No changes; current menu unchanged"
    meta_path = data / "menu-edition.json"
    meta = read(meta_path) if meta_path.exists() else {}
    old_day = meta.get("capturedOn")
    if old_day:
        old_day = date.fromisoformat(old_day).isoformat()
        if day < old_day:
            raise ValueError("Capture date precedes current edition")
    slug = old_day or ("before-" + day)
    archive_path = data / "menu-archive" / (slug + ".json")
    # Never overwrite an existing archive, including same-day menu replacements.
    n = 2
    while archive_path.exists():
        archive_path = data / "menu-archive" / (slug + f"-v{n}.json")
        n += 1
    label = meta.get("label") or f"Menu previously displayed (archived {day})"
    record = {"label": label, "capturedOn": old_day, "archivedOn": day, "sections": current}
    if apply:
        write(archive_path, record)
        write(current_path, new)
        write(meta_path, {"label": f"Menu captured {day}", "capturedOn": day})
    return f"{'Archived' if apply else 'Would archive'} {archive_path.name}; {'updated' if apply else 'would update'} {sum(len(s['items']) for s in new)} dishes"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("photo_json", type=Path, help="Reviewed full-menu transcription")
    parser.add_argument("--date", required=True, help="Photo capture date, YYYY-MM-DD, Mountain time")
    parser.add_argument("--apply", action="store_true", help="Apply reviewed transcription to source JSON")
    args = parser.parse_args()
    print(prepare(read(args.photo_json), args.date, args.apply))


if __name__ == "__main__":
    main()
