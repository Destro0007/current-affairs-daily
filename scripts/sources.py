"""Free, reusable sources (both CC BY-SA 4.0, credited on every page and PDF):

- Wikipedia "Portal:Current events/<date>": one page per day of world news, each line citing a news report.
- Wikipedia "<year> in India": dated India events (appointments, launches, awards, sports, policy...).

Only Wikipedia's public API is used, with an honest bot user agent, as Wikipedia's bot policy asks.
(PIB answers automated requests with HTTP 403, so it is not scraped.)
"""
import datetime as dt
import re
import time
import urllib.parse
import urllib.request

from textutil import categorize, clip, sentences, short_id, strip_tags

UA = "RozCurrentAffairsBot/1.0 (https://github.com/Destro0007/current-affairs-daily)"
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
MONTH_NAMES = ["January", "February", "March", "April", "May", "June", "July", "August", "September",
               "October", "November", "December"]


def get(url, tries=3, timeout=40):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return ""
            last = e
        except Exception as e:  # network hiccups: retry with backoff
            last = e
        time.sleep(2 * (i + 1))
    raise last


def raw_url(page):
    return "https://en.wikipedia.org/w/index.php?" + urllib.parse.urlencode({"title": page, "action": "raw"})


def page_url(page):
    return "https://en.wikipedia.org/wiki/" + urllib.parse.quote(page.replace(" ", "_"))


# ---- wikitext -> text ---------------------------------------------------------
def first_ref(s):
    """(url, publisher) of the first cited source in a line, from <ref>{{cite ...}}</ref> or [url label]."""
    for ref in re.findall(r"(?is)<ref[^>/]*>(.*?)</ref>", s):
        url = re.search(r"\|\s*(?:url|archive-url)\s*=\s*(https?://[^\s|}]+)", ref)
        if not url:
            url = re.search(r"(https?://[^\s|}\]]+)", ref)
        if url:
            pub = re.search(r"\|\s*(?:work|website|newspaper|publisher|agency)\s*=\s*([^|}]+)", ref)
            label = wiki_plain(pub.group(1))[0] if pub else urllib.parse.urlparse(url.group(1)).netloc.replace("www.", "")
            return url.group(1), label
    m = re.search(r"\[(https?://\S+)\s+([^\]]+)\]", s)
    return (m.group(1), m.group(2).strip()) if m else (None, None)


def wiki_plain(s):
    links = re.findall(r"\[(https?://\S+)\s+([^\]]+)\]", s)
    s = re.sub(r"(?is)<ref[^>]*/>|<ref[^>]*>.*?</ref>", "", s)
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    s = re.sub(r"\{\{(?:nowrap|nobr|lang\|[a-z-]+)\|([^{}]*)\}\}", r"\1", s, flags=re.I)
    s = re.sub(r"\{\{(?:INRConvert|INR)\|([\d.,]+)\|?(crore|lakh|c|l)?[^{}]*\}\}",
               lambda m: "₹" + m.group(1) + {"c": " crore", "l": " lakh", "crore": " crore", "lakh": " lakh"}.get(m.group(2) or "", ""), s)
    s = re.sub(r"\{\{(?:convert|cvt)\|([\d.,]+)\|([^|}]+)[^{}]*\}\}", r"\1 \2", s, flags=re.I)
    for _ in range(3):
        s = re.sub(r"\{\{[^{}]*\}\}", "", s)
    s = re.sub(r"\[\[(?:File|Image):[^\]]*\]\]", "", s)
    s = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]+)\]\]", r"\1", s)
    s = re.sub(r"\[https?://\S+\s+([^\]]+)\]", "", s)
    s = re.sub(r"\[https?://\S+\]", "", s)
    s = re.sub(r"'{2,}", "", s)
    s = re.sub(r"\(\s*[,;]?\s*\)", "", s)
    s = strip_tags(s)
    return re.sub(r"\s+([.,;:])", r"\1", s).strip(" *–-"), links


# ---- Portal:Current events ------------------------------------------------------
WIKI_SECTIONS = {
    "armed conflicts": "Conflicts", "arts": "Culture", "business": "Economy", "disasters": "Disasters",
    "health": "Health", "international": "Diplomacy", "law": "Law & Crime", "politics": "Politics",
    "science": "Science", "sports": "Sports", "environment": "Environment",
}
SECTION_CAT = {"Economy": "economy", "Science": "science", "Sports": "sports", "Environment": "environment",
               "Health": "health", "Culture": "awards", "Diplomacy": "intl"}
INDIA = re.compile(r"\b(India|Indian|New Delhi|Delhi|Mumbai|Modi|Lok Sabha|Rajya Sabha|ISRO|BCCI|Reserve Bank of India|"
                   r"Kerala|Tamil Nadu|Karnataka|Maharashtra|Gujarat|Bihar|Uttar Pradesh|West Bengal|Assam|Punjab|"
                   r"Rajasthan|Jammu|Kashmir|Ladakh|Manipur|Odisha|Telangana|Andhra Pradesh|Kolkata|Chennai|Bengaluru|Hyderabad|Gukesh|Kohli|Bumrah|Neeraj Chopra|Rupee|Sensex|Nifty)\b")


def events_page(day):
    return f"Portal:Current events/{day.year} {day.strftime('%B')} {day.day}"


def parse_current_events(raw, day, purl):
    """Each leaf bullet becomes one item, tagged with its section and story."""
    items, section, parents = [], "", {}
    for line in raw.splitlines():
        line = line.strip()
        hd = re.match(r"^'''(.+?)'''\s*$", line) or re.match(r"^;\s*(.+)$", line)
        if hd:
            name = wiki_plain(hd.group(1))[0].lower()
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
        india = bool(INDIA.search(text + " " + topic))
        if india:
            cat = SECTION_CAT.get(section) or categorize("", text)
        else:
            cat = "world"
        items.append(make_item("wce", day, text, links[0][0], links[0][1].strip(), purl,
                               ("India · " if india else "") + section, topic, cat))
    return items


def clean_label(s):
    return re.sub(r"^[\s(]+|[\s)]+$", "", (s or "").replace("''", "")).strip()


def make_item(prefix, day, text, url, via, purl, org, topic, cat):
    via = clean_label(via)
    sents = sentences(text)
    return {"id": prefix + short_id(day.isoformat(), text[:120]), "src": "Wikipedia", "date": day.isoformat(),
            "title": clip(sents[0] if sents else text, 170), "url": url, "via": via, "wiki": purl,
            "org": org, "topic": clip(topic, 90), "summary": clip(text, 520), "points": [], "cat": cat}


# ---- "<year> in India" -----------------------------------------------------------
DATE_RE = re.compile(r"^(\d{1,2})\s+(" + "|".join(MONTH_NAMES) + r")\b\s*[:–—-]?\s*", re.I)


def parse_year_in_india(raw, year, purl, since):
    """Dated bullets under == Events == / === Month ===; '* 5 January' heads may hold '**' children."""
    items, month, in_events, head_day = [], None, False, None
    for line in raw.splitlines():
        s = line.strip()
        h2 = re.match(r"^==\s*([^=].*?)\s*==$", s)
        if h2:
            in_events = h2.group(1).lower().startswith("event")
            month = None
            continue
        h3 = re.match(r"^===+\s*(.+?)\s*===+$", s)
        if h3:
            name = wiki_plain(h3.group(1))[0]
            month = next((i for i, m in enumerate(MONTH_NAMES, 1) if name.lower().startswith(m.lower())), month)
            if any(name.lower().startswith(m.lower()) for m in MONTH_NAMES):
                in_events = True
            head_day = None
            continue
        if not in_events or not month:
            continue
        m = re.match(r"^(\*+)\s*(.+)$", s)
        if not m:
            continue
        depth, body = len(m.group(1)), m.group(2)
        url, via = first_ref(body)
        text = wiki_plain(body)[0]
        dm = DATE_RE.match(text)
        if dm:
            mon = next(i for i, n in enumerate(MONTH_NAMES, 1) if n.lower() == dm.group(2).lower())
            try:
                day = dt.date(year, mon, int(dm.group(1)))
            except ValueError:
                continue
            text = text[dm.end():].strip()
            if depth == 1:
                head_day = day
        elif depth > 1 and head_day:
            day = head_day
        else:
            continue
        if len(text) < 30 or day < since:
            continue
        cat = categorize("", text)
        items.append(make_item("win", day, text, url or purl, via or "Wikipedia", purl, "India", "", cat))
    return items


# ---- official RSS feeds (listed in config.json "feeds") ----------------------------
def parse_rss(xml_text, feed, since):
    import email.utils
    import xml.etree.ElementTree as ET
    root = ET.fromstring(xml_text.encode("utf-8"))
    items = []
    for it in root.iter("item"):
        title = strip_tags(it.findtext("title") or "")
        link = (it.findtext("link") or "").strip()
        if not title or not link.startswith("http"):
            continue
        try:
            when = email.utils.parsedate_to_datetime(it.findtext("pubDate") or "").astimezone(IST).date()
        except (TypeError, ValueError):
            continue
        if when < since:
            continue
        desc = strip_tags(it.findtext("description") or "")
        summary = clip(desc if len(desc) > len(title) + 20 else title, 360)
        items.append({"id": "rss" + short_id(link), "src": feed["name"], "date": when.isoformat(),
                      "title": clip(title, 200), "url": link, "via": feed["name"], "org": feed.get("org", feed["name"]),
                      "topic": "", "summary": summary, "points": [], "cat": feed.get("cat") or categorize("", title)})
    return items


def fetch_feeds(feeds, since, log=print):
    items = []
    for feed in feeds:
        try:
            found = parse_rss(get(feed["url"]), feed, since)
        except Exception as e:
            log(f"Feed {feed['name']}: {e}")
            continue
        log(f"Feed {feed['name']}: {len(found)} items since {since}")
        items += found
    return items


def fetch_current_events(days, log=print):
    items = []
    for day in days:
        page = events_page(day)
        try:
            found = parse_current_events(get(raw_url(page)), day, page_url(page))
        except Exception as e:
            log(f"Current events {day}: {e}")
            continue
        log(f"Current events {day}: {len(found)} items")
        items += found
        time.sleep(0.5)
    return items


def fetch_india_year(today, since, log=print):
    items = []
    for year in sorted({since.year, today.year}):
        page = f"{year} in India"
        try:
            found = parse_year_in_india(get(raw_url(page)), year, page_url(page), since)
        except Exception as e:
            log(f"{page}: {e}")
            continue
        found = [i for i in found if i["date"] <= today.isoformat()]
        log(f"{page}: {len(found)} dated events since {since}")
        items += found
    return items
