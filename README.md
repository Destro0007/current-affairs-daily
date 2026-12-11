# Roz Current Affairs

Free daily current affairs for UPSC, SSC, Banking, Railways, State PSC and Defence exam aspirants:
a web page, a printable PDF and a 10-question quiz for every day, plus a monthly PDF compilation.

Live: https://daily-current-affairs-pdf.pages.dev

## How it works (fully automatic)

1. `.github/workflows/collect.yml` runs every 3 hours. `scripts/collect.py` reads the
   [PIB](https://pib.gov.in) English national press-release feed and Wikipedia's
   [Current events portal](https://en.wikipedia.org/wiki/Portal:Current_events), keeps a short
   extract (2 sentences + up to 3 key numbers) and the source link, and saves it in `data/items/YYYY-MM-DD.json`.
2. The deploy workflow (`deploy-current-affairs.yml` in `Destro0007/exam-photo-resizer`, which holds the
   Cloudflare token) checks out this repo a few times a day, collects again, runs `scripts/build.py`
   and uploads the site to Cloudflare Pages, then pings IndexNow (Bing/Yandex) with new pages.

`build.py` ranks stories by exam relevance, groups them by subject, writes the day page, the PDF
(`pdfgen.py`), a WhatsApp/Telegram share card image (`ogimage.py`), the quiz, monthly pages, sitemap and robots.txt.

## Settings: `config.json`

`siteUrl`, `indexNowKey`, `googleSiteVerification` (paste the Search Console code here),
`referrals` (rotating offer links, one per page) and `upiId` (tip box with QR).

## Sources and licences

- PIB material may be reproduced with acknowledgement; every story links to its release.
- Wikipedia text is CC BY-SA 4.0 and is credited on every page and PDF that uses it.
- Fonts: DejaVu (see `assets/fonts/LICENSE-DejaVu.txt`). Code: MIT.

## Local run

```
pip install -r requirements.txt
python -m unittest discover -s tests
python scripts/collect.py data/items
python scripts/build.py data/items site pages-manifest.json
```
