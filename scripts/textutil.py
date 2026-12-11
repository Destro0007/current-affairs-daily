"""Plain-text helpers: HTML/wiki cleanup, sentence splitting, summaries, categories, ranking."""
import hashlib
import html
import re

ABBREV = ("Shri", "Smt", "Dr", "Mr", "Mrs", "Ms", "Prof", "Sh", "Rs", "No", "Nos", "St", "Lt", "Gen", "Col",
          "Maj", "Capt", "Hon", "Jr", "Sr", "Govt", "Dept", "Co", "Ltd", "Pvt", "Inc", "vs", "etc", "approx",
          "Kum", "Adm", "Cdr", "Brig", "Vol", "Fig", "Art", "Sec", "Corp", "Bros", "Mt", "U.S", "i.e", "e.g")
_ABBR_RE = re.compile(r"\b(" + "|".join(re.escape(a) for a in ABBREV) + r")\.\s", re.I)


def strip_tags(s):
    s = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", s)
    s = re.sub(r"(?i)<br\s*/?>", " ", s)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s).replace("\xa0", " ").replace("\u200b", "")
    return re.sub(r"\s+", " ", s).strip()


def sentences(text):
    """Split prose into sentences without breaking on Shri. / Dr. / Rs. / initials."""
    t = _ABBR_RE.sub(lambda m: m.group(1) + "\x00 ", text)
    t = re.sub(r"\b([A-Z])\.\s(?=[A-Z])", "\\1\x00 ", t)  # initials like "A. K. Singh"
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"“‘(₹])", t)
    return [p.replace("\x00", ".").strip() for p in parts if len(p.strip()) > 2]


def clip(s, n):
    if len(s) <= n:
        return s
    cut = s[:n].rsplit(" ", 1)[0].rstrip(",;:-")
    return cut + "…"


NUM_RE = re.compile(r"(?:₹|Rs\.?|INR|US\$|\$)?\s?\d[\d,]*(?:\.\d+)?\s?(?:%|per cent|percent|crore|lakh|million|billion|trillion|km|MW|GW|tonnes?|kg|hectares?)?", re.I)


def has_fact(s):
    """True if a sentence carries a number other than a bare year or date."""
    for m in NUM_RE.finditer(s):
        tok = m.group(0).strip()
        digits = re.sub(r"\D", "", tok)
        if not digits:
            continue
        if re.fullmatch(r"(19|20)\d\d", tok):
            continue
        if len(digits) >= 2 or re.search(r"[₹%$]|crore|lakh|million|billion|per cent", tok, re.I):
            return True
    return False


BOILER = re.compile(r"^(\*+|PIB|\(Release ID.*|Follow us.*|.*Posted On:.*|Visitor Counter.*|\(Lead text.*|"
                    r"Click here.*|.*@PIB.*|To view .*click.*|Download.*|Read this release in.*|"
                    r"[A-Z]{2,5}/[A-Z]{2,5}/?.{0,40})$", re.I)


def summarize(paragraphs, title):
    """Return (summary, key_points) built from the release's own sentences."""
    sents = []
    for p in paragraphs:
        if BOILER.match(p) or len(p) < 30:
            continue
        sents += [s for s in sentences(p) if 25 <= len(s) <= 600]
    if not sents:
        return "", []
    summary = sents[0]
    if len(summary) < 200 and len(sents) > 1 and len(summary) + len(sents[1]) < 430:
        summary += " " + sents[1]
    summary = clip(summary, 460)
    points = []
    for s in sents[1:]:
        if s in summary or not has_fact(s) or len(s) > 280:
            continue
        if re.match(r"^(It|This|These|They|He|She|That|Those|Also|However)\b", s):
            continue
        points.append(s)
        if len(points) == 3:
            break
    return summary, points


def short_id(*parts):
    return hashlib.sha1("|".join(parts).encode()).hexdigest()[:12]


# ---- exam categories --------------------------------------------------------
CATEGORIES = [
    # key, label, words matched against ministry + title (lower case)
    ("economy", "Economy & Banking", ["finance", "rbi", "reserve bank", "gdp", "inflation", "bank", "tax", "gst",
                                      "trade", "commerce", "export", "import", "corporate affairs", "sebi", "msme",
                                      "fiscal", "economic", "investment", "startup", "industry", "statistics", "cpi", "iip"]),
    ("defence", "Defence & Security", ["defence", "army", "navy", "naval", "air force", "drdo", "exercise", "missile",
                                       "coast guard", "border", "military", "warship", "submarine", "raksha", "home affairs",
                                       "security", "terror", "police", "bsf", "crpf"]),
    ("science", "Science & Technology", ["isro", "space", "science", "technology", "electronics", "information technology",
                                         "csir", "satellite", "artificial intelligence", " ai ", "quantum", "semiconductor",
                                         "earth sciences", "atomic", "nuclear", "biotech", "research", "digital", "cyber", "telecom"]),
    ("environment", "Environment & Energy", ["environment", "climate", "forest", "wildlife", "tiger", "biodiversity",
                                             "ramsar", "power", "renewable", "solar", "coal", "petroleum", "energy",
                                             "hydrogen", "pollution", "wetland", "mines", "jal ", "water"]),
    ("intl", "India & the World", ["external affairs", "bilateral", "mou", "summit", "foreign", "ambassador",
                                   "visit to", "g20", "brics", "quad", "united nations", " un ", "asean", "joint statement",
                                   "agreement", "president of", "prime minister of"]),
    ("health", "Health & Education", ["health", "ayush", "medical", "vaccine", "disease", "education", "school",
                                      "university", "skill", "nep", "students", "hospital", "tb ", "nutrition", "women and child"]),
    ("agri", "Agriculture & Rural", ["agricultur", "farmer", "kisan", "rural", "fisheries", "animal husbandry", "dairy",
                                     "cooperation", "food", "crop", "msp", "panchayat", "consumer affairs"]),
    ("infra", "Infrastructure & Transport", ["railway", "road", "highway", "shipping", " port", "civil aviation", "airport",
                                             "housing", "urban", "metro", "smart cit", "logistics", "steel"]),
    ("sports", "Sports", ["sports", "youth affairs", "olympic", "championship", "medal", "khelo", "cricket", "athlete",
                          "tournament", "chess", "hockey", "badminton"]),
    ("awards", "Awards, Days & Culture", ["award", "prize", "honour", "honor", "padma", "culture", "heritage", "unesco",
                                          "festival", "day is", "observes", "celebrat", "tourism", "anniversary"]),
    ("schemes", "Governance & Schemes", ["yojana", "scheme", "mission", "cabinet", "policy", "bill", "act,", "portal",
                                         "launch", "programme", "abhiyan", "parliament", "lok sabha", "rajya sabha", "election"]),
]
CAT_LABEL = {k: v for k, v, _ in CATEGORIES}
CAT_LABEL.update({"misc": "Other National News", "world": "World News"})
CAT_ORDER = ["schemes", "economy", "intl", "defence", "science", "environment", "health", "agri", "infra",
             "awards", "sports", "misc", "world"]


def categorize(org, title):
    text = f" {org} {title} ".lower()
    best, score = "misc", 0
    for key, _, words in CATEGORIES:
        s = sum(2 if w in title.lower() else 1 for w in words if w in text)
        if s > score:
            best, score = key, s
    return best


POS = ["approve", "launch", "inaugurat", "mou", "agreement", "scheme", "yojana", "mission", "record", "first",
       "highest", "index", "report", "ranking", "award", "exercise", "isro", "gdp", "inflation", "policy", "bill",
       "summit", "dedicate", "foundation stone", "crore", "signed", "satellite", "missile", "tiger", "ramsar",
       "gi tag", "unesco", "year end review", "cabinet", "commission", "survey", "data", "released", "new"]
NEG = ["greet", "condol", "wishes", "birth anniversary", "tribute", "pays homage", "text of", "english rendering",
       "press conference", "statement by", "addresses", "interacts", "calls on", "chairs", "reviews", "visits",
       "meeting", "swachhata", "rozgar mela", "photo", "curtain raiser", "media", "webinar", "seminar", "workshop",
       "recruitment", "tender", "corrigendum"]


WORLD_WEIGHT = {"Diplomacy": 5, "Economy": 5, "Science": 5, "Environment": 4, "Politics": 3, "Health": 3,
                "Sports": 2, "Culture": 2, "Conflicts": 1, "Disasters": 0, "World": 1, "Law & Crime": -2}


def importance(item):
    t = (item.get("title", "") + " ").lower()
    if item.get("cat") == "world":
        return WORLD_WEIGHT.get(item.get("org", ""), 1) + (2 if has_fact(item.get("summary", "")) else 0)
    s = sum(2 for w in POS if w in t) - sum(3 for w in NEG if w in t)
    if item.get("points"):
        s += 1 + len(item["points"])
    if item.get("cat") in ("schemes", "economy", "intl", "science", "defence", "environment"):
        s += 2
    if "text of" in t or "english rendering" in t:
        s -= 10
    return s
