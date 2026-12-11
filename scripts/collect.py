"""Fetch Wikipedia's daily current events and "<year> in India" events and merge them into data/items/YYYY-MM-DD.json.

Usage: python scripts/collect.py [data_dir]
Safe to run many times a day: each run refreshes the recent days (editors keep improving them).
The first run (fewer than 5 days saved) backfills about 30 days so the archive is not empty.
"""
import datetime as dt
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sources import IST, fetch_current_events, fetch_feeds, fetch_india_year  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return []


def save(path, items):
    items.sort(key=lambda i: i["id"])
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(items, fh, ensure_ascii=False, separators=(",", ":"))
        fh.write("\n")


def merge(data_dir, new_items):
    """Per day and per source (id prefix), fresh items replace the old ones."""
    by_day = {}
    for it in new_items:
        by_day.setdefault(it["date"], []).append(it)
    changed = 0
    for day, fresh in by_day.items():
        path = os.path.join(data_dir, f"{day}.json")
        old = load(path)
        prefixes = {i["id"][:3] for i in fresh}
        seen, merged = set(), []
        for i in [i for i in old if i["id"][:3] not in prefixes] + fresh:
            if i["id"] not in seen:
                seen.add(i["id"])
                merged.append(i)
        if sorted(merged, key=lambda i: i["id"]) != sorted(old, key=lambda i: i["id"]):
            changed += len({i["id"] for i in merged} - {i["id"] for i in old})
            save(path, merged)
    return changed


def main():
    data_dir = sys.argv[1] if len(sys.argv) > 1 else "data/items"
    os.makedirs(data_dir, exist_ok=True)
    today = dt.datetime.now(IST).date()
    backfill = len(glob.glob(os.path.join(data_dir, "*.json"))) < 5
    span = 30 if backfill else 3
    days = [today - dt.timedelta(days=k) for k in range(span, -1, -1)]
    items = fetch_current_events(days)
    items += fetch_india_year(today, today - dt.timedelta(days=45 if backfill else 12))
    with open(os.path.join(ROOT, "config.json"), encoding="utf-8") as fh:
        feeds = json.load(fh).get("feeds", [])
    items += fetch_feeds(feeds, today - dt.timedelta(days=30 if backfill else 4))
    n = merge(data_dir, items)
    print(f"Added {n} new items")


if __name__ == "__main__":
    main()
