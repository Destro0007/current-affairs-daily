"""Turn a day's raw items into a digest: ranked stories by exam category, top 5, and a 10-question quiz."""
import datetime as dt
import random
import re

from textutil import CAT_LABEL, CAT_ORDER, clip, importance, sentences

TOP_N = 30
WORLD_N = 8
INDIA_WORDS = re.compile(r"\b(India|Indian|New Delhi|Modi|Pakistan|China|Bangladesh|Nepal|Sri Lanka|Bhutan|Myanmar|Maldives|Afghanistan)\b")


def nice_date(iso):
    d = dt.date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%B %Y')}"


def slug_date(iso):
    d = dt.date.fromisoformat(iso)
    return f"{d.day}-{d.strftime('%B-%Y').lower()}"


def _words(t):
    return set(re.findall(r"[a-z0-9]{3,}", t.lower()))


def dedupe(items):
    """Drop a story already told by another source (same day, mostly the same words)."""
    out = []
    for it in sorted(items, key=lambda i: (i["id"][:3] != "win", i["id"])):
        w = _words(it["summary"])
        if any(len(w & _words(o["summary"])) / max(1, min(len(w), len(_words(o["summary"])))) > 0.6 for o in out):
            continue
        out.append(it)
    return out


def build_digest(day, items):
    items = dedupe([i for i in items if i.get("summary")])
    for i in items:
        i["via"] = re.sub(r"^[\s(]+|[\s)]+$", "", (i.get("via") or "").replace("''", ""))
    for i in items:
        i["score"] = importance(i) + (4 if i["org"].startswith("India") else 0)
    india = sorted([i for i in items if i["cat"] != "world"], key=lambda i: (-i["score"], i["id"]))
    world = sorted([i for i in items if i["cat"] == "world"], key=lambda i: (-i["score"], i["id"]))
    top, rest = india[:TOP_N], india[TOP_N:]
    world, rest = world[:WORLD_N], rest + world[WORLD_N:]
    sections = []
    for cat in CAT_ORDER:
        group = world if cat == "world" else [i for i in top if i["cat"] == cat]
        if group:
            sections.append({"key": cat, "label": CAT_LABEL[cat], "items": group})
    headlines = (top + world)[:5]
    return {"date": day, "nice": nice_date(day), "slug": slug_date(day), "sections": sections,
            "top5": headlines, "more": rest, "world": world, "count": len(items),
            "quiz": make_quiz(day, top + world)}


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
    for sent in item.get("points", []) + sentences(item["summary"]):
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
            if sent[m.end():m.end() + 1] in "–-/:" and m.end() < len(sent) or sent[max(0, m.start() - 1):m.start()] in ("–", "-", "/", ":"):
                continue  # scores, ranges and times make ambiguous blanks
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
        return {"q": f"Fill in the blank: {stem}", "ctx": item.get("topic") or item["org"], "a": answer, "wrong": opts, "src": item["url"], "t": item["title"]}
    return None


COUNTRIES = ["India", "Pakistan", "China", "Bangladesh", "Nepal", "Sri Lanka", "Bhutan", "Myanmar", "Maldives",
             "Afghanistan", "Japan", "South Korea", "North Korea", "Indonesia", "Malaysia", "Singapore", "Thailand",
             "Vietnam", "Philippines", "Australia", "New Zealand", "Iran", "Iraq", "Israel", "Saudi Arabia",
             "United Arab Emirates", "Qatar", "Turkey", "Egypt", "Nigeria", "Kenya", "South Africa", "Ethiopia",
             "Sudan", "Russia", "Ukraine", "Germany", "France", "Italy", "Spain", "Poland", "United Kingdom",
             "Netherlands", "Sweden", "Norway", "United States", "Canada", "Mexico", "Brazil", "Argentina",
             "Chile", "Colombia", "Venezuela", "Peru", "Syria", "Lebanon", "Yemen", "Taiwan", "Bolivia", "Ecuador"]
COUNTRY_RE = re.compile(r"\b(" + "|".join(sorted(map(re.escape, COUNTRIES), key=len, reverse=True)) + r")\b")


def country_question(item, rng):
    for sent in sentences(item["summary"]):
        if not 50 <= len(sent) <= 230:
            continue
        found = COUNTRY_RE.findall(sent)
        if len(set(found)) != 1:
            continue  # one country only, so the blank has a single answer
        answer = found[0]
        wrong = rng.sample([c for c in COUNTRIES if c != answer and c not in sent], 3)
        stem = COUNTRY_RE.sub("_____", sent)
        return {"q": f"Fill in the blank: {stem}", "ctx": item.get("topic") or item["org"], "a": answer,
                "wrong": wrong, "src": item["url"], "t": item["title"]}
    return None


def make_quiz(day, pool):
    rng = random.Random(day)
    qs, used = [], set()
    for maker in (number_question, country_question):
        for it in pool:
            if len(qs) >= (6 if maker is number_question else 10):
                break
            if it["id"] in used:
                continue
            q = maker(it, rng)
            if q:
                qs.append(q)
                used.add(it["id"])
    out = []
    for q in qs[:10]:
        options = q["wrong"] + [q["a"]]
        rng.shuffle(options)
        out.append({"q": q["q"], "ctx": q.get("ctx", ""), "o": options, "a": options.index(q["a"]), "src": q["src"], "t": q["t"]})
    return out
