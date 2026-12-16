"""Build the static site: day pages, PDFs, quiz, monthly archive, sitemap, IndexNow manifest.

Usage: python scripts/build.py data/items site pages-manifest.json
"""
import datetime as dt
import glob
import hashlib
import html
import json
import os
import re
import shutil
import sys
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from art import CAT_COLOR, HERO, LOGO, ORNAMENT, TELEGRAM, WHATSAPP, icon  # noqa: E402
from digest import build_digest, nice_date  # noqa: E402
from sources import IST  # noqa: E402

ROOT = os.path.dirname(HERE)
CFG = json.load(open(os.path.join(ROOT, "config.json"), encoding="utf-8"))
SITE = (os.environ.get("SITE_URL") or CFG["siteUrl"]).rstrip("/")
NAME = CFG.get("siteName", "Roz Current Affairs")
KEY = CFG.get("indexNowKey", "")
E = html.escape
NOW = dt.datetime.now(IST)
TODAY = NOW.date().isoformat()
EXAMS = "UPSC, SSC, Banking, Railways, State PSC & Defence exams"

# Sister sites (all free, same owner): shown in the footer so visitors find the others.
NETWORK = [
    ("🏦", "IFSC code finder", "https://destro0007.github.io/ifsc-code-finder/"),
    ("📸", "Exam photo & signature resizer", "https://exam-photo-resizer.pages.dev/"),
    ("📈", "Mutual fund NAV today", "https://mf-nav-today.pages.dev/"),
    ("🧾", "UPI QR poster maker", "https://upi-qr-maker.pages.dev/"),
    ("📰", "Daily current affairs PDF", "https://daily-current-affairs-pdf.pages.dev/"),
    ("🌫️", "India AQI today", "https://india-aqi-today.pages.dev/"),
]


def network_links():
    return " · ".join(f'<a href="{u}" rel="noopener">{e} {h(n)}</a>' for e, n, u in NETWORK if not u.startswith(SITE))


def h(s):
    return E(str(s), quote=True)


# ---- money: rotating referral + UPI tip ---------------------------------------
OFFERS = [o for o in CFG.get("referrals", []) if str(o.get("url", "")).startswith("https://")]
UPI = CFG.get("upiId", "")
UPI_OK = bool(re.fullmatch(r"[A-Za-z0-9._-]{2,256}@[A-Za-z][A-Za-z0-9]{1,64}", UPI))


def offer(key):
    if not OFFERS:
        return ""
    o = OFFERS[int(hashlib.sha1(key.encode()).hexdigest(), 16) % len(OFFERS)]
    text = o.get("text") or CFG.get("offerText", "Today's offer")
    return (f'<p class="offer"><span>{h(text)}:</span> <a href="{h(o["url"])}" rel="sponsored noopener" target="_blank">'
            f'<b>Check it out</b></a> <small>(referral link, this site may earn a commission)</small></p>')


def upi_link():
    return "upi://pay?" + urllib.parse.urlencode({"pa": UPI, "pn": CFG.get("upiName", NAME), "cu": "INR",
                                                  "tn": f"Support {NAME}"}, safe="@")


def tip():
    if not UPI_OK:
        return ""
    return (f'<div class="tip"><div><b>Did this help your preparation?</b> Keep this free daily PDF going with any amount by UPI.</div>'
            f'<a class="btn saff" href="{h(upi_link())}">Support by UPI</a>'
            f'<img src="/upi.svg" alt="UPI QR code" width="120" height="120" loading="lazy"><small>UPI ID: {h(UPI)}</small></div>')


# ---- page shell -------------------------------------------------------------
CSS = """
:root{--paper:#f8f3e8;--card:#fffdf7;--ink:#221c15;--soft:#5d5346;--saff:#e0661b;--sun:#f2a541;--green:#12664f;--navy:#1d2b4f;--rule:#e6dac2}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,"Noto Sans",sans-serif}
a{color:var(--navy)}h1,h2,h3,.serif{font-family:Georgia,"Noto Serif","Times New Roman",serif;line-height:1.25}
.wrap{max-width:860px;margin:0 auto;padding:0 16px}
.mast{border-bottom:3px double var(--ink);background:var(--card)}
.mast .wrap{display:flex;align-items:center;justify-content:space-between;gap:10px;padding-top:10px;padding-bottom:8px}
.brand{display:flex;align-items:center;gap:8px;text-decoration:none;color:var(--ink);font:700 21px/1 Georgia,serif}
.brand b{color:var(--saff)}.mast nav a{font-size:14px;margin-left:12px;color:var(--soft);text-decoration:none;font-weight:600}
.strip{background:var(--ink);color:#f8f3e8;font-size:12.5px;letter-spacing:.06em;text-transform:uppercase}
.strip .wrap{display:flex;justify-content:space-between;padding-top:5px;padding-bottom:5px;gap:8px}
.orn{display:block;width:180px;height:14px;margin:18px auto;color:var(--saff)}
.hero{display:grid;grid-template-columns:1.1fr .9fr;gap:16px;align-items:center;padding:20px 0 4px}
.hero h1{font-size:clamp(28px,6vw,42px);margin:.1em 0}.hero p{color:var(--soft);margin:.4em 0 1em}
.hero-art{width:100%;height:auto}
.kicker{font:700 12px/1 system-ui;letter-spacing:.14em;text-transform:uppercase;color:var(--saff)}
.btns{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}
.btn{display:inline-flex;align-items:center;gap:6px;padding:10px 14px;border-radius:10px;border:2px solid var(--ink);background:var(--card);color:var(--ink);font-weight:700;text-decoration:none;font-size:15px;cursor:pointer;box-shadow:3px 3px 0 var(--ink)}
.btn:active{transform:translate(2px,2px);box-shadow:1px 1px 0 var(--ink)}
.btn.wa{background:#1f9e57;color:#fff}.btn.tg{background:#2a8bc9;color:#fff}.btn.saff{background:var(--saff);color:#fff}.btn.navy{background:var(--navy);color:#fff}
.dayhead{display:flex;gap:16px;align-items:center;margin:20px 0 6px}
.leaf{flex:none;width:86px;text-align:center;background:var(--card);border:2px solid var(--ink);border-radius:10px;overflow:hidden;box-shadow:3px 3px 0 var(--ink);position:relative}
.leaf .m{background:var(--saff);color:#fff;font:700 12px/1 system-ui;letter-spacing:.12em;padding:8px 0 6px;text-transform:uppercase}
.leaf .d{font:700 38px/1.05 Georgia,serif;padding:4px 0 0}.leaf .w{font-size:11px;color:var(--soft);padding-bottom:6px;text-transform:uppercase;letter-spacing:.08em}
.leaf:before,.leaf:after{content:"";position:absolute;top:-3px;width:8px;height:8px;border-radius:50%;background:var(--ink)}.leaf:before{left:20px}.leaf:after{right:20px}
.dayhead h1{font-size:clamp(24px,5.2vw,34px);margin:0}
.note{font-size:13.5px;color:var(--soft)}
.top5{background:var(--card);border:2px solid var(--ink);border-radius:12px;padding:14px 16px;margin:16px 0;background-image:linear-gradient(90deg,transparent 30px,#f3c1a5 30px,#f3c1a5 32px,transparent 32px)}
.top5 h2{margin:0 0 6px 24px;font-size:20px}.top5 ol{margin:0;padding-left:44px}.top5 li{margin:6px 0}
.sec{margin:26px 0 10px;display:flex;align-items:center;gap:10px;border-bottom:2px solid var(--ink);padding-bottom:6px}
.sec h2{margin:0;font-size:22px}.stamp{width:36px;height:36px;border-radius:50%;display:grid;place-items:center;color:#fff;flex:none}
.card{background:var(--card);border:1px solid var(--rule);border-left:5px solid var(--c,var(--navy));border-radius:10px;padding:12px 14px;margin:10px 0}
.card h3{margin:0 0 4px;font-size:18px}.card .org{font-size:12.5px;font-weight:700;color:var(--c,var(--soft));text-transform:uppercase;letter-spacing:.04em}
.card p{margin:.35em 0}.card ul{margin:.3em 0 .2em;padding-left:20px}.card li{margin:3px 0;font-size:15px}
.src{font-size:13px;color:var(--soft)}
.quiz{background:var(--navy);color:#fdf6e9;border-radius:14px;padding:16px;margin:26px 0;box-shadow:5px 5px 0 var(--saff)}
.quiz h2{margin:0 0 4px;color:#fff}.quiz .qq{background:rgba(255,255,255,.07);border-radius:10px;padding:10px 12px;margin:12px 0}
.quiz .qq p{margin:0 0 8px;font-weight:600}.ctx{display:block;color:#f2c48a;font-size:12.5px;margin-bottom:4px}
.opt{display:block;width:100%;text-align:left;margin:6px 0;padding:10px 12px;border-radius:8px;border:1.5px solid rgba(255,255,255,.35);background:transparent;color:inherit;font:inherit;font-size:15px;cursor:pointer}
.opt.ok{background:#1f9e57;border-color:#1f9e57}.opt.no{background:#b4372b;border-color:#b4372b}
.qq .why{display:none;font-size:13px;margin-top:6px}.qq.done .why{display:block}.qq .why a{color:#ffd27a}
.score{display:none;text-align:center;padding:10px;background:#fdf6e9;color:var(--ink);border-radius:10px}.score b{font:700 30px Georgia,serif;color:var(--saff)}
.more{columns:2 280px;font-size:14.5px;padding-left:18px}.more li{margin:4px 0;break-inside:avoid}
.week{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:12px;margin:12px 0}
.week a{text-decoration:none;color:var(--ink)}.week .leaf{width:auto}.week .t{font-size:12.5px;padding:0 8px 8px;color:var(--soft);line-height:1.35}
.months{display:flex;flex-wrap:wrap;gap:8px;padding:0;list-style:none}.months a{display:block;padding:8px 12px;border:1.5px solid var(--ink);border-radius:8px;background:var(--card);text-decoration:none;font-weight:600;color:var(--ink)}
.offer{background:#fff1df;border:1.5px dashed var(--saff);border-radius:10px;padding:10px 12px;font-size:15px}
.tip{display:grid;grid-template-columns:1fr auto;gap:8px 14px;align-items:center;background:var(--card);border:2px solid var(--green);border-radius:12px;padding:14px;margin:22px 0}
.tip img{grid-row:span 2}.tip small{color:var(--soft)}
.pager{display:flex;justify-content:space-between;gap:10px;margin:20px 0}
footer{margin-top:30px;border-top:3px double var(--ink);padding:16px 0 40px;font-size:13px;color:var(--soft);background:var(--card)}
.crumb{font-size:13px;margin-top:12px;color:var(--soft)}.crumb a{color:var(--soft)}
.ic{vertical-align:middle;flex:none}
@media(max-width:640px){.hide-s{display:none}.hero{grid-template-columns:1fr}.hero-art{max-width:300px;margin:0 auto;order:-1}.mast nav a:not(:last-child){display:none}.btn{font-size:14px;padding:9px 12px}.tip{grid-template-columns:1fr}.tip img{grid-row:auto}}
"""

QUIZ_JS = """
(function(){var q=document.querySelectorAll('.qq'),n=0,s=0,box=document.getElementById('score');
q.forEach(function(el){var a=+el.dataset.a;el.querySelectorAll('.opt').forEach(function(b,i){b.onclick=function(){if(el.classList.contains('done'))return;el.classList.add('done');
b.classList.add(i===a?'ok':'no');el.querySelectorAll('.opt')[a].classList.add('ok');n++;if(i===a)s++;if(n===q.length){box.style.display='block';
document.getElementById('sc').textContent=s+'/'+q.length;var t=box.dataset.t.replace('{s}',s+'/'+q.length);document.getElementById('wa2').href='https://wa.me/?text='+encodeURIComponent(t);box.scrollIntoView({behavior:'smooth',block:'center'});}};});});})();
"""

SHARE_JS = """
document.querySelectorAll('[data-share]').forEach(function(b){if(!navigator.share){b.style.display='none';return}b.onclick=function(){navigator.share({title:document.title,text:b.dataset.share,url:location.href.split('#')[0]}).catch(function(){})}});
"""


def page(path, title, desc, body, og_img=None, extra_head="", scripts=""):
    url = f"{SITE}{path}"
    gsv = CFG.get("googleSiteVerification", "")
    og = og_img or f"{SITE}/og.png"
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{h(title)}</title>
<meta name="description" content="{h(desc)}"><link rel="canonical" href="{h(url)}">
<meta property="og:type" content="website"><meta property="og:title" content="{h(title)}"><meta property="og:description" content="{h(desc)}">
<meta property="og:url" content="{h(url)}"><meta property="og:image" content="{h(og)}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#221c15">
{f'<meta name="google-site-verification" content="{h(gsv)}">' if gsv else ''}
<link rel="icon" href="/favicon.svg" type="image/svg+xml">{extra_head}
<style>{CSS}</style></head><body>
<header class="mast"><div class="wrap"><a class="brand" href="/">{LOGO}<span><b>Roz</b> Current Affairs</span></a>
<nav><a href="/quiz/">Daily quiz</a><a href="/archive/">Archive</a><a href="/#latest">Today</a></nav></div></header>
<div class="strip"><div class="wrap"><span>{NOW.strftime('%A, %-d %B %Y')}</span><span class="hide-s">Free daily PDF · No login</span></div></div>
<main class="wrap">{body}</main>
<footer><div class="wrap"><p><b>{h(NAME)}</b> collects the day's India and world news every few hours for {EXAMS}.
Story text is adapted from Wikipedia's <a href="https://en.wikipedia.org/wiki/Portal:Current_events">Current events portal</a> and
<a href="https://en.wikipedia.org/wiki/{NOW.year}_in_India">{NOW.year} in India</a> by Wikipedia contributors, and is available under
<a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>. Every story links to the original news report: check it before you quote a figure.
Not affiliated with the Government of India or Wikipedia.</p>
<p><a href="/">Home</a> · <a href="/archive/">All days</a> · <a href="/quiz/">Quiz</a> · <a href="/about/">About</a> · <a href="/sitemap.xml">Sitemap</a></p>
<p class="sister"><b>📘 Exam &amp; job kits:</b> <a href=https://topmate.io/gulzar_ahmed14 rel=noopener>2027 exam planner, fresher resume kit, 90 AI prompts (from ₹49)</a><br><b>More free tools:</b> {network_links()}</p></div></footer>
<script>{SHARE_JS}</script>{scripts}</body></html>"""


def leaf(iso, link=None, extra=""):
    d = dt.date.fromisoformat(iso)
    inner = (f'<div class="leaf"><div class="m">{d.strftime("%b %Y")}</div><div class="d">{d.day}</div>'
             f'<div class="w">{d.strftime("%A")}</div>{extra}</div>')
    return f'<a href="{link}">{inner}</a>' if link else inner


def share_text(dg):
    lines = [f"📰 Current Affairs – {dg['nice']}", ""]
    lines += [f"{n}. {i['title']}" for n, i in enumerate(dg["top5"], 1)]
    lines += ["", f"📄 Free PDF + 🎯 10-question quiz: {SITE}/{dg['date']}/"]
    return "\n".join(lines)


def share_buttons(dg):
    text = share_text(dg)
    url = f"{SITE}/{dg['date']}/"
    return (f'<div class="btns"><a class="btn saff" href="/{dg["date"]}/{pdf_name(dg)}">{icon("pdf")} Download PDF</a>'
            f'<a class="btn wa" href="https://wa.me/?text={urllib.parse.quote(text)}" target="_blank" rel="noopener">{WHATSAPP} WhatsApp</a>'
            f'<a class="btn tg" href="https://t.me/share/url?url={urllib.parse.quote(url)}&amp;text={urllib.parse.quote(text)}" target="_blank" rel="noopener">{TELEGRAM} Telegram</a>'
            f'<button class="btn" data-share="{h(text)}">{icon("share")} Share</button></div>')


def post_feed(digests):
    """post.json: ready-made posts for the Telegram channel robot (one per finished day, newest last)."""
    posts = []
    for dg in digests[-3:]:
        if dg["date"] >= TODAY:
            continue  # the day is still being written up
        url = f"{SITE}/{dg['date']}/"
        text = "\n".join([f"📰 Current Affairs · {dg['nice']}", ""] + [f"{n}. {i['title']}" for n, i in enumerate(dg["top5"], 1)]
                         + ["", "📄 Free PDF, all stories and a 10-question quiz:", url,
                            "", "📘 2027 exam calendar & planner (every UPSC/SSC date), ₹49:", "https://topmate.io/gulzar_ahmed14"])
        polls = []
        for q in dg["quiz"]:
            if len(polls) >= 5:
                break
            if len(q["q"]) > 220 or sum(ch.isdigit() for ch in q["q"]) > 12 or "₹ crore" in q["q"].lower() or "amount in" in q["q"].lower():
                continue  # tables of figures make poor polls
            opts = [str(o)[:100] for o in q["o"]]
            if 2 <= len(opts) <= 10 and len(set(opts)) == len(opts):
                polls.append({"q": (q["q"] if len(q["q"]) <= 300 else q["q"][:297] + "…"), "options": opts, "correct": q["a"],
                              "explanation": (q.get("ctx") or "")[:200]})
        posts.append({"id": f"ca-{dg['date']}", "date": dg["date"], "photo": f"{url}og.png", "text": text[:1024],
                      "button": {"text": "📄 PDF + full quiz", "url": url}, "polls": polls})
    return {"site": SITE, "posts": posts}


def pdf_name(dg):
    return f"current-affairs-{dg['slug']}.pdf"


def card(it):
    c = CAT_COLOR.get(it["cat"], "#1d2b4f")
    pts = "".join(f"<li>{h(p)}</li>" for p in it.get("points", []))
    if it.get("wiki"):
        src = (f'Source: <a href="{h(it["url"])}" rel="noopener nofollow" target="_blank">{h(it.get("via") or "news report")} ↗</a> · '
               f'via <a href="{h(it["wiki"])}" rel="noopener" target="_blank">Wikipedia</a>')
    else:
        src = f'<a href="{h(it["url"])}" rel="noopener" target="_blank">Read the full release on {h(it.get("via") or "source")} ↗</a>'
    summary = it["summary"]
    if not it["title"].endswith("…") and summary.startswith(it["title"]):
        summary = summary[len(it["title"]):].strip()
    org = it["org"] + (f" · {it['topic']}" if it.get("topic") else "")
    return (f'<article class="card" style="--c:{c}"><div class="org">{h(org)}</div><h3>{h(it["title"])}</h3>'
            f'{f"<p>{h(summary)}</p>" if summary else ""}{f"<ul>{pts}</ul>" if pts else ""}<div class="src">{src}</div></article>')


def quiz_html(dg, heading=True):
    if not dg["quiz"]:
        return ""
    qs = []
    for n, q in enumerate(dg["quiz"], 1):
        opts = "".join(f'<button class="opt" type="button">{"ABCD"[i]}. {h(o)}</button>' for i, o in enumerate(q["o"]))
        ctx = f'<small class="ctx">News: {h(q["ctx"])}</small>' if q.get("ctx") else ""
        qs.append(f'<div class="qq" data-a="{q["a"]}">{ctx}<p>Q{n}. {h(q["q"])}</p>{opts}'
                  f'<div class="why">Answer: {"ABCD"[q["a"]]}. From: <a href="{h(q["src"])}" target="_blank" rel="noopener">{h(q["t"])}</a></div></div>')
    t = f"🎯 I scored {{s}} in the Current Affairs quiz for {dg['nice']}. Can you beat me? {SITE}/{dg['date']}/#quiz"
    return (f'<section class="quiz" id="quiz">{"<h2>" + icon("quiz") + " Daily quiz: " + str(len(qs)) + (" question" if len(qs) == 1 else " questions") + "</h2>" if heading else ""}'
            f'<p class="note" style="color:#d9d3c7">Tap an option. Score shows at the end.</p>{"".join(qs)}'
            f'<div class="score" id="score" data-t="{h(t)}">Your score <b id="sc"></b><br>'
            f'<a class="btn wa" id="wa2" href="#" target="_blank" rel="noopener">{WHATSAPP} Challenge friends on WhatsApp</a></div></section>')


def day_page(dg, prev, nxt):
    d = dg["date"]
    live = d == TODAY
    note = (f"Updating through the day · last updated {NOW.strftime('%-I:%M %p')} IST" if live else
            f"{dg['count']} stories · every one cited to a news report")
    top = "".join(f'<li><a href="#s{n}">{h(i["title"])}</a></li>' for n, i in enumerate(dg["top5"]))
    secs = []
    n = 0
    for s in dg["sections"]:
        cards = []
        for it in s["items"]:
            anchor = ""
            if it in dg["top5"]:
                anchor = f'<span id="s{dg["top5"].index(it)}"></span>'
            cards.append(anchor + card(it))
            n += 1
        extra = ('<p class="note">Adapted from Wikipedia\'s Current events portal (CC BY-SA 4.0). Links go to the original reports.</p>'
                 if s["key"] == "world" else "")
        secs.append(f'<div class="sec"><span class="stamp" style="background:{CAT_COLOR[s["key"]]}">{icon(s["key"])}</span>'
                    f'<h2>{h(s["label"])}</h2></div>{extra}{"".join(cards)}')
        if len(secs) == 3:
            secs.append(offer(d))
    more = ""
    if dg["more"]:
        more = ('<div class="sec"><span class="stamp" style="background:#6b5d4b">' + icon("misc") + '</span><h2>Also released today</h2></div><ul class="more">'
                + "".join(f'<li><a href="{h(i["url"])}" target="_blank" rel="noopener">{h(i["title"])}</a></li>' for i in dg["more"][:60]) + "</ul>")
    pager = '<nav class="pager">' + (f'<a class="btn" href="/{prev}/">← {h(nice_date(prev))}</a>' if prev else "<span></span>") + \
            (f'<a class="btn" href="/{nxt}/">{h(nice_date(nxt))} →</a>' if nxt else "") + "</nav>"
    body = (f'<div class="crumb"><a href="/">Home</a> › <a href="/month/{d[:7]}/">{dt.date.fromisoformat(d).strftime("%B %Y")}</a> › {h(dg["nice"])}</div>'
            f'<div class="dayhead">{leaf(d)}<div><div class="kicker">Daily current affairs</div><h1>Current Affairs {h(dg["nice"])}</h1>'
            f'<div class="note">{h(note)}</div></div></div>{share_buttons(dg)}'
            f'<section class="top5"><h2>Top 5 in 60 seconds</h2><ol>{top}</ol></section>'
            f'{"".join(secs)}{quiz_html(dg)}{more}{tip()}{pager}')
    title = f"Current Affairs {dg['nice']} – Daily PDF & Quiz | {NAME}"
    desc = (f"Current affairs {dg['nice']} for {EXAMS}: " + "; ".join(i["title"] for i in dg["top5"][:3]))[:300]
    ld = json.dumps({"@context": "https://schema.org", "@type": "Article", "headline": f"Current Affairs {dg['nice']}",
                     "datePublished": d, "dateModified": NOW.isoformat(timespec="minutes"), "inLanguage": "en-IN",
                     "image": f"{SITE}/{d}/og.png", "publisher": {"@type": "Organization", "name": NAME}}, ensure_ascii=False)
    return page(f"/{d}/", title, desc, body, og_img=f"{SITE}/{d}/og.png",
                extra_head=f'<script type="application/ld+json">{ld}</script>', scripts=f"<script>{QUIZ_JS}</script>")


def home_page(digests):
    latest = digests[-1]
    recent = list(reversed(digests[-8:-1]))
    week = "".join(f'<a href="/{dg["date"]}/">{leaf(dg["date"], extra=f"""<div class="t">{h(dg["top5"][0]["title"][:70]) if dg["top5"] else ""}</div>""")}</a>' for dg in recent)
    months = sorted({dg["date"][:7] for dg in digests}, reverse=True)
    mlinks = "".join(f'<li><a href="/month/{m}/">{dt.date.fromisoformat(m + "-01").strftime("%B %Y")}</a></li>' for m in months)
    heads = "".join(card(i) for i in latest["top5"])
    body = (f'<section class="hero"><div><div class="kicker">Every morning · free · no login</div>'
            f'<h1>Today\'s current affairs, in one page and one PDF.</h1>'
            f'<p>Short, cited notes on India and world news for {EXAMS}. Top 5 stories, key numbers, a 10-question quiz, and a PDF you can save offline.</p>'
            f'<div class="btns"><a class="btn navy" href="/{latest["date"]}/">Read {h(latest["nice"])}</a>'
            f'<a class="btn" href="/quiz/">{icon("quiz")} Take quiz</a></div></div>{HERO}</section>'
            f'{ORNAMENT}<div id="latest" class="dayhead">{leaf(latest["date"])}<div><div class="kicker">Latest</div>'
            f'<h2 class="serif" style="margin:0;font-size:26px">Current Affairs {h(latest["nice"])}</h2></div></div>'
            f'{share_buttons(latest)}{heads}<p><a class="btn navy" href="/{latest["date"]}/">See all {latest["count"]} stories, PDF and quiz →</a></p>'
            f'{offer("home")}'
            + (f'{ORNAMENT}<h2>Previous days</h2><div class="week">{week}</div>' if recent else "")
            + f'<h2>Monthly compilations</h2><ul class="months">{mlinks}</ul>{tip()}')
    return page("/", f"Daily Current Affairs PDF {latest['nice']} – Free Quiz for UPSC, SSC, Banking | {NAME}",
                f"Free daily current affairs PDF and quiz for {EXAMS}, from cited news reports. Updated every few hours.",
                body, og_img=f"{SITE}/{latest['date']}/og.png")


def month_page(month, days):
    m = dt.date.fromisoformat(month + "-01")
    label = m.strftime("%B %Y")
    rows = []
    for dg in reversed(days):
        tops = "".join(f"<li>{h(i['title'])}</li>" for i in dg["top5"][:3])
        rows.append(f'<div class="dayhead">{leaf(dg["date"], f"/{dg["date"]}/")}<div><h3 style="margin:0">'
                    f'<a href="/{dg["date"]}/">Current Affairs {h(dg["nice"])}</a></h3><ul class="note" style="margin:4px 0;padding-left:18px">{tops}</ul>'
                    f'<a href="/{dg["date"]}/{pdf_name(dg)}">PDF</a> · <a href="/{dg["date"]}/#quiz">Quiz</a></div></div>')
    fname = f"current-affairs-{label.lower().replace(' ', '-')}.pdf"
    body = (f'<div class="crumb"><a href="/">Home</a> › <a href="/archive/">Archive</a> › {label}</div>'
            f'<h1>Current Affairs {label}: Monthly PDF & daily notes</h1><p>All {len(days)} daily digests for {label} in one place, plus a single PDF with the top stories of every day for revision.</p>'
            f'<div class="btns"><a class="btn saff" href="/month/{month}/{fname}">{icon("pdf")} Download {label} PDF</a>'
            f'<a class="btn wa" href="https://wa.me/?text={urllib.parse.quote(f"📚 Current Affairs {label} – monthly PDF for revision, free: {SITE}/month/{month}/")}" target="_blank" rel="noopener">{WHATSAPP} Share</a></div>'
            f'{offer("month" + month)}{"".join(rows)}{tip()}')
    return page(f"/month/{month}/", f"Current Affairs {label} PDF – Monthly Compilation | {NAME}",
                f"Free monthly current affairs PDF for {label}: daily top stories for {EXAMS}.", body), fname


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def main():
    data_dir, out, manifest_path = sys.argv[1:4]
    from ogimage import make_og
    from pdfgen import day_pdf, month_pdf
    if os.path.exists(out):
        shutil.rmtree(out)
    os.makedirs(out)
    files = sorted(glob.glob(os.path.join(data_dir, "*.json")))
    digests = []
    for f in files:
        day = os.path.basename(f)[:-5]
        if day > TODAY:
            continue
        items = json.load(open(f, encoding="utf-8"))
        dg = build_digest(day, items)
        if dg["top5"]:
            digests.append(dg)
    if not digests:
        sys.exit("No data to build")
    manifest = {}

    def emit(path, text, also=b""):
        write(os.path.join(out, path.strip("/"), "index.html") if path.endswith("/") else os.path.join(out, path.strip("/")), text)
        if path.endswith("/"):
            manifest[f"{SITE}{path}"] = hashlib.sha1(re.sub(r"last updated [^<]*IST|<div class=\"strip\">.*?</div></div>", "", text).encode() + also).hexdigest()[:16]

    dates = [dg["date"] for dg in digests]
    # Thin days (news still being written up) get their quiz topped up to 10 from the two days before.
    for n, dg in enumerate(digests):
        seen = {q["q"] for q in dg["quiz"]}
        for old in reversed(digests[max(0, n - 2):n]):
            for q in old["quiz"]:
                if len(dg["quiz"]) >= 10:
                    break
                if q["q"] not in seen:
                    seen.add(q["q"])
                    dg["quiz"].append(dict(q, ctx=f'{old["nice"]} · {q.get("ctx", "")}'.rstrip(" ·")))
    for n, dg in enumerate(digests):
        prev = dates[n - 1] if n else None
        nxt = dates[n + 1] if n + 1 < len(dates) else None
        emit(f"/{dg['date']}/", day_page(dg, prev, nxt))
        day_pdf(dg, os.path.join(out, dg["date"], pdf_name(dg)), SITE)
        make_og(dg, os.path.join(out, dg["date"], "og.png"))
    emit("/", home_page(digests))
    latest = digests[-1]
    quiz_body = (f'<div class="dayhead">{leaf(latest["date"])}<div><div class="kicker">Daily quiz</div><h1>Current Affairs Quiz {h(latest["nice"])}</h1>'
                 f'<div class="note">Questions from today\'s news. New quiz every day.</div></div></div>'
                 f'{quiz_html(latest)}<p><a class="btn navy" href="/{latest["date"]}/">Revise the notes for these questions →</a></p>'
                 f'<h2>Earlier quizzes</h2><ul>' + "".join(f'<li><a href="/{d}/#quiz">Quiz {h(nice_date(d))}</a></li>' for d in reversed(dates[-30:-1])) + "</ul>")
    emit("/quiz/", page("/quiz/", f"Daily Current Affairs Quiz {latest['nice']} – 10 MCQs | {NAME}",
                        f"Free daily current affairs quiz {latest['nice']}: 10 MCQs for {EXAMS}, made from the day's news.",
                        quiz_body, og_img=f"{SITE}/{latest['date']}/og.png", scripts=f"<script>{QUIZ_JS}</script>"))
    by_month = {}
    for dg in digests:
        by_month.setdefault(dg["date"][:7], []).append(dg)
    for month, days in by_month.items():
        html_text, fname = month_page(month, days)
        emit(f"/month/{month}/", html_text)
        month_pdf(month, days, os.path.join(out, "month", month, fname), SITE)
    arch = "".join(f'<h2><a href="/month/{m}/">{dt.date.fromisoformat(m + "-01").strftime("%B %Y")}</a></h2><p>'
                   + " · ".join(f'<a href="/{dg["date"]}/">{dt.date.fromisoformat(dg["date"]).day}</a>' for dg in by_month[m]) + "</p>"
                   for m in sorted(by_month, reverse=True))
    emit("/archive/", page("/archive/", f"Current Affairs Archive – Every Day's PDF | {NAME}",
                           "Archive of daily current affairs notes, PDFs and quizzes.", f"<h1>Archive</h1>{arch}"))
    about = (f"<h1>About {h(NAME)}</h1><p>{h(NAME)} is a free, automatic daily current affairs digest for {EXAMS}. "
             "A robot reads Wikipedia's Current events portal and the year-in-India article several times a day, picks the stories most "
             "likely to be asked in exams, and groups them by subject. Wikipedia volunteers write each line with a citation to a "
             "news report, and every story here links to that report.</p><p>Summaries are automatic and may miss context: "
             "always check the linked release before quoting a figure in an exam or interview.</p>")
    emit("/about/", page("/about/", f"About {NAME}", f"How {NAME} makes its free daily current affairs PDF.", about))
    emit("/404.html", page("/404.html", "Page not found", "Page not found",
                           f'<h1>Page not found</h1><p><a class="btn navy" href="/">Go to today\'s current affairs</a></p>'))
    shutil.copy(os.path.join(out, latest["date"], "og.png"), os.path.join(out, "og.png"))
    write(os.path.join(out, "favicon.svg"), LOGO.replace('class="logo" ', 'xmlns="http://www.w3.org/2000/svg" '))
    if UPI_OK:
        import segno
        segno.make(upi_link(), error="m").save(os.path.join(out, "upi.svg"), scale=4, border=2)
    if KEY:
        write(os.path.join(out, f"{KEY}.txt"), KEY)
    write(os.path.join(out, "post.json"), json.dumps(post_feed(digests), ensure_ascii=False, indent=1))
    urls = [u for u in manifest if not u.endswith("404.html")]
    lastmod = {f"{SITE}/{d}/": d for d in dates}
    sm = "".join(f"<url><loc>{E(u)}</loc><lastmod>{lastmod.get(u, TODAY)}</lastmod></url>" for u in sorted(urls))
    write(os.path.join(out, "sitemap.xml"), f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>')
    write(os.path.join(out, "robots.txt"), f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    write(os.path.join(out, "_headers"), "/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n"
          "/*.pdf\n  Cache-Control: public, max-age=3600\n/*.png\n  Cache-Control: public, max-age=3600\n")
    json.dump(manifest, open(manifest_path, "w"), indent=0)
    print(f"Built {len(digests)} days, {len(manifest)} pages into {out}")


if __name__ == "__main__":
    main()
