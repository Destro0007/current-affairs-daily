"""Free, reusable sources.

PIB (Press Information Bureau, Government of India) press releases: PIB allows its material to be
reproduced with acknowledgement. We keep a short extract and always link to the release.
Wikipedia "Portal:Current events": CC BY-SA 4.0, credited on every page that uses it.
"""
import datetime as dt
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

from textutil import categorize, clip, sentences, short_id, strip_tags, summarize

UA = "RozCurrentAffairsBot/1.0 (+https://github.com/Destro0007/current-affairs-daily)"
PIB_RSS = "https://pib.gov.in/RssMain.aspx?ModId=6&Lang=1&Regid=3"
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
MONTHS = {m: i for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}


def get(url, tries=3, timeout=40):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:  # network hiccups: retry with backoff
            last = e
            time.sleep(2 * (i + 1))
    raise last


# ---- PIB --------------------------------------------------------------------
def parse_pib_rss(xml_text):
    """Return [(title, link, prid)] from the PIB RSS feed (tolerates broken XML)."""
    out = []
    try:
        root = ET.fromstring(xml_text.encode("utf-8"))
        rows = [(i.findtext("title") or "", i.findtext("link") or "") for i in root.iter("item")]
    except ET.ParseError:
        rows = re.findall(r"(?s)<item>.*?<title>(.*?)</title>.*?<link>(.*?)</link>", xml_text)
    seen = set()
    for title, link in rows:
        title = strip_tags(re.sub(r"<!\[CDATA\[(.*?)\]\]>", r"\1", title, flags=re.S))
        link = strip_tags(re.sub(r"<!\[CDATA\[(.*?)\]\]>", r"\1", link, flags=re.S))
        m = re.search(r"PRID=(\d+)", link, re.I)
        if not m or not title or m.group(1) in seen:
            continue
        seen.add(m.group(1))
        out.append((title, f"https://pib.gov.in/PressReleasePage.aspx?PRID={m.group(1)}", m.group(1)))
    return out


def parse_pib_release(page, title=""):
    """Pull ministry, posting date (IST) and paragraphs out of a PIB release page."""
    ministry = ""
    m = re.search(r'(?is)class="[^"]*MinistryNameSub[^"]*"[^>]*>(.*?)</div>', page)
    if m:
        ministry = strip_tags(m.group(1))
    date = None
    m = re.search(r"Posted On:\s*(\d{1,2})\s+([A-Za-z]{3})[A-Za-z]*\s+(\d{4})", strip_tags(page[:200000]))
    if m and m.group(2).lower() in MONTHS:
        date = dt.date(int(m.group(3)), MONTHS[m.group(2).lower()], int(m.group(1))).isoformat()
    if not title:
        m = re.search(r"(?is)<h2[^>]*>(.*?)</h2>", page)
        title = strip_tags(m.group(1)) if m else ""
    body = page
    m = re.search(r"(?is)Posted On:(.*)", page)
    if m:
        body = m.group(1)
    body = re.split(r"(?i)\(Release ID:|\*\s*\*\s*\*|<footer", body)[0]
    paras = [strip_tags(p) for p in re.findall(r"(?is)<p\b[^>]*>(.*?)</p>", body)]
    paras = [p for p in paras if len(p) > 25]
    if not paras:  # fall back to meta description
        m = re.search(r'(?is)<meta[^>]+(?:name|property)="(?:og:)?description"[^>]+content="([^"]*)"', page)
        if m:
            paras = [strip_tags(m.group(1))]
    return {"ministry": ministry, "date": date, "title": title, "paras": paras}


def fetch_pib(skip_ids=(), limit=250, log=print):
    rss = get(PIB_RSS)
    rows = parse_pib_rss(rss)
    log(f"PIB RSS: {len(rows)} releases")
    items, today = [], dt.datetime.now(IST).date().isoformat()
    for title, link, prid in rows[:limit]:
        iid = "pib" + prid
        if iid in skip_ids:
            continue
        try:
            rel = parse_pib_release(get(link), title)
        except Exception as e:
            log(f"  skip {prid}: {e}")
            continue
        summary, points = summarize(rel["paras"], title)
        org = rel["ministry"] or "Government of India"
        items.append({"id": iid, "src": "PIB", "date": rel["date"] or today, "title": clip(title, 220),
                      "url": link, "org": clip(org, 90), "summary": summary, "points": points,
                      "cat": categorize(org, title)})
        time.sleep(0.4)
    if rows and not items and not skip_ids:
        log("::warning::PIB pages fetched but nothing parsed; page layout may have changed")
    return items


# ---- Wikipedia current events -------------------------------------------------
WIKI_SECTIONS = {
    "armed conflicts": "Conflicts", "arts": "Culture", "business": "Economy", "disasters": "Disasters",
    "health": "Health", "international": "Diplomacy", "law": "Law", "politics": "Politics",
    "science": "Science", "sports": "Sports", "environment": "Environment",
}


def wiki_url(day):
    page = f"Portal:Current_events/{day.year}_{day.strftime('%B')}_{day.day}"
    return ("https://en.wikipedia.org/w/index.php?" + urllib.parse.urlencode({"title": page, "action": "raw"}),
            "https://en.wikipedia.org/wiki/" + urllib.parse.quote(page))


def wiki_plain(s):
    links = re.findall(r"\[(https?://\S+)\s+([^\]]+)\]", s)
    s = re.sub(r"<ref[^>]*>.*?</ref>|<ref[^>]*/>", "", s, flags=re.S)
    for _ in range(3):
        s = re.sub(r"\{\{[^{}]*\}\}", "", s)
    s = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]+)\]\]", r"\1", s)
    s = re.sub(r"\[https?://\S+\s+([^\]]+)\]", "", s)
    s = re.sub(r"\[https?://\S+\]", "", s)
    s = re.sub(r"'{2,}", "", s)
    s = re.sub(r"\(\s*[,;]?\s*\)", "", s)
    s = strip_tags(s)
    return re.sub(r"\s+([.,;])", r"\1", s).strip(" *"), links


def parse_wiki(raw, day, page_url):
    """Each leaf bullet becomes one world-news item, tagged with its section and story."""
    items, section, parents = [], "", {}
    for line in raw.splitlines():
        line = line.strip()
        h = re.match(r"^'''(.+?)'''\s*$", line) or re.match(r"^;\s*(.+)$", line)
        if h:
            name = wiki_plain(h.group(1))[0].lower()
            section = next((v for k, v in WIKI_SECTIONS.items() if name.startswith(k)), "World")
            parents = {}
            continue
        m = re.match(r"^(\*+)\s*(.+)$", line)
        if not m:
            continue
        depth, body = len(m.group(1)), m.group(2)
        text, links = wiki_plain(body)
        parents[depth] = text
        for d in list(parents):
            if d > depth:
                del parents[d]
        if not links or len(text) < 40:  # topic headings carry no source link
            continue
        topic = " / ".join(parents[d] for d in sorted(parents) if d < depth and len(parents[d]) < 80)
        sents = sentences(text)
        title = clip(sents[0] if sents else text, 160)
        items.append({"id": "wiki" + short_id(day.isoformat(), text[:120]), "src": "Wikipedia", "date": day.isoformat(),
                      "title": title, "url": links[0][0], "via": links[0][1].strip(), "wiki": page_url,
                      "org": section, "topic": clip(topic, 90), "summary": clip(text, 460), "points": [], "cat": "world"})
    return items


def fetch_wiki(days, log=print):
    items = []
    for day in days:
        raw_url, page_url = wiki_url(day)
        try:
            found = parse_wiki(get(raw_url), day, page_url)
        except Exception as e:
            log(f"Wikipedia {day}: {e}")
            continue
        log(f"Wikipedia {day}: {len(found)} items")
        items += found
    return items
