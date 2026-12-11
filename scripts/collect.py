"""Fetch new PIB releases and Wikipedia world news and merge them into data/items/YYYY-MM-DD.json.

Usage: python scripts/collect.py [data_dir]
Safe to run many times a day: known releases are skipped, Wikipedia days are refreshed.
"""
import datetime as dt
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sources import IST, fetch_pib, fetch_wiki  # noqa: E402


def load(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return []


def save(path, items):
    items.sort(key=lambda i: (i["src"] != "PIB", i["id"]))
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(items, fh, ensure_ascii=False, separators=(",", ":"))
        fh.write("\n")


def merge(data_dir, new_items):
    by_day = {}
    for it in new_items:
        by_day.setdefault(it["date"], []).append(it)
    changed = 0
    for day, fresh in by_day.items():
        path = os.path.join(data_dir, f"{day}.json")
        old = load(path)
        wiki_fresh = [i for i in fresh if i["src"] == "Wikipedia"]
        keep = [i for i in old if not (wiki_fresh and i["src"] == "Wikipedia")]
        ids = {i["id"] for i in keep}
        add = [i for i in fresh if i["id"] not in ids]
        if add or (wiki_fresh and len(keep) != len(old)):
            save(path, keep + add)
            changed += len(add)
    return changed


def main():
    data_dir = sys.argv[1] if len(sys.argv) > 1 else "data/items"
    os.makedirs(data_dir, exist_ok=True)
    today = dt.datetime.now(IST).date()
    recent = sorted(glob.glob(os.path.join(data_dir, "*.json")))[-4:]
    seen = {i["id"] for p in recent for i in load(p)}
    items = []
    try:
        items += fetch_pib(skip_ids=seen)
    except Exception as e:
        print(f"::warning::PIB fetch failed: {e}")
    items += fetch_wiki([today - dt.timedelta(days=2), today - dt.timedelta(days=1), today])
    n = merge(data_dir, items)
    print(f"Added {n} new items")


if __name__ == "__main__":
    main()
