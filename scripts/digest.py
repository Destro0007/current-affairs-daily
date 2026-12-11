"""Turn a day's raw items into a digest: ranked stories by exam category, top 5, and a 10-question quiz."""
import datetime as dt
import random
import re

from textutil import CAT_LABEL, CAT_ORDER, clip, importance

TOP_N = 30
WORLD_N = 8
INDIA_WORDS = re.compile(r"\b(India|Indian|New Delhi|Modi|Pakistan|China|Bangladesh|Nepal|Sri Lanka|Bhutan|Myanmar|Maldives|Afghanistan)\b")


def nice_date(iso):
    d = dt.date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%B %Y')}"


def slug_date(iso):
    d = dt.date.fromisoformat(iso)
    return f"{d.day}-{d.strftime('%B-%Y').lower()}"


def build_digest(day, items):
    pib = [i for i in items if i["src"] == "PIB" and i.get("summary")]
    for i in pib:
        i["score"] = importance(i)
    pib.sort(key=lambda i: (-i["score"], i["id"]))
    top, rest = pib[:TOP_N], pib[TOP_N:]
    world = [i for i in items if i["src"] == "Wikipedia"]
    world.sort(key=lambda i: (not INDIA_WORDS.search(i["summary"]), -len(i["summary"]) // 120, i["id"]))
    world = world[:WORLD_N]
    sections = []
    for cat in CAT_ORDER:
        group = [i for i in top if i["cat"] == cat]
        if cat == "world":
            group = world
        if group:
            sections.append({"key": cat, "label": CAT_LABEL[cat], "items": group})
    headlines = (top[:5] or world[:5])
    return {"date": day, "nice": nice_date(day), "slug": slug_date(day), "sections": sections,
            "top5": headlines, "more": rest, "world": world, "count": len(pib) + len(world),
            "quiz": make_quiz(day, top, world)}


# ---- quiz -------------------------------------------------------------------
QNUM = re.compile(r"(₹\s?|Rs\.?\s?|US\$\s?|\$)?(\d{1,3}(?:,\d{2,3})+|\d+(?:\.\d+)?)(\s?(?:%|per cent|lakh crore|crore|lakh|million|billion|trillion|km|MW|GW|GWh|tonnes|hectares))?", re.I)


def _fmt(value, like):
    """Format a distractor the way the original number was written."""
    decimals = len(like.split(".")[1]) if "." in like else 0
    if decimals:
        s = f"{value:.{decimals}f}"
    else:
        s = str(int(round(value)))
    if "," in like:
        n, _, frac = s.partition(".")
        if re.search(r"\d,\d\d,\d{3}", like):  # Indian grouping: 12,34,567
            head, groups = n[:-3], [n[-3:]]
            while len(head) > 2:
                groups.insert(0, head[-2:])
                head = head[:-2]
            n = ",".join(([head] if head else []) + groups)
        else:
            n = f"{int(n):,}"
        s = n + ("." + frac if frac else "")
    return s


def number_question(item, rng):
    for sent in item.get("points", []):
        if len(sent) < 60 or len(sent) > 240:
            continue
        cands = []
        for m in QNUM.finditer(sent):
            num = m.group(2)
            plain = num.replace(",", "")
            if re.fullmatch(r"(19|20)\d\d", plain) and not m.group(1) and not m.group(3):
                continue  # years make poor questions
            try:
                v = float(plain)
            except ValueError:
                continue
            if v < 3 and not m.group(3):
                continue
            cands.append((m, v))
        if not cands:
            continue
        m, v = max(cands, key=lambda c: (bool(c[0].group(1) or c[0].group(3)), c[1]))
        unit_pre, unit_post = m.group(1) or "", m.group(3) or ""
        factors = [0.5, 0.75, 1.25, 1.5, 2, 3]
        rng.shuffle(factors)
        opts, seen = [], {m.group(2)}
        for f in factors:
            d = _fmt(v * f, m.group(2))
            if d not in seen and float(d.replace(",", "")) > 0:
                seen.add(d)
                opts.append(unit_pre + d + unit_post)
            if len(opts) == 3:
                break
        if len(opts) < 3:
            continue
        answer = unit_pre + m.group(2) + unit_post
        stem = sent[:m.start()] + "_____" + sent[m.end():]
        return {"q": f"Fill in the blank: {stem}", "ctx": clip(item["title"], 140), "a": answer, "wrong": opts, "src": item["url"], "t": item["title"]}
    return None


def ministry_question(item, orgs, rng):
    org = item["org"]
    others = [o for o in orgs if o != org]
    if len(others) < 3 or org in ("Government of India", ""):
        return None
    wrong = rng.sample(others, 3)
    return {"q": f"Which ministry or body issued this news: “{clip(item['title'], 150)}”?", "a": org, "wrong": wrong,
            "src": item["url"], "t": item["title"]}


def make_quiz(day, top, world):
    rng = random.Random(day)
    qs = []
    for it in top:
        q = number_question(it, rng)
        if q:
            qs.append(q)
        if len(qs) == 6:
            break
    orgs = sorted({i["org"] for i in top if i["org"] not in ("Government of India", "")})
    used = {q["t"] for q in qs}
    for it in top:
        if len(qs) >= 10:
            break
        if it["title"] in used:
            continue
        q = ministry_question(it, orgs, rng)
        if q:
            qs.append(q)
            used.add(it["title"])
    out = []
    for q in qs[:10]:
        options = q["wrong"] + [q["a"]]
        rng.shuffle(options)
        out.append({"q": q["q"], "ctx": q.get("ctx", ""), "o": options, "a": options.index(q["a"]), "src": q["src"], "t": q["t"]})
    return out
