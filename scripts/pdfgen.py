"""Printable A4 PDFs: one per day (notes + quiz with answer key) and one per month (top stories of every day)."""
import os

from fpdf import FPDF
from fpdf.enums import XPos, YPos

FONTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "fonts")
INK, SAFF, NAVY, GREEN, SOFT = (34, 28, 21), (224, 102, 27), (29, 43, 79), (18, 102, 79), (93, 83, 70)
NL = {"new_x": XPos.LMARGIN, "new_y": YPos.NEXT}


GLYPH_FIX = str.maketrans({"৳": "Tk ", "₩": "KRW ", "₦": "NGN ", "₱": "PHP ", "₫": "VND ", "₭": "LAK ", "₮": "MNT "})


class Doc(FPDF):
    def normalize_text(self, text):
        return super().normalize_text(text.translate(GLYPH_FIX))

    def __init__(self, site, label):
        super().__init__(format="A4")
        self.site, self.label = site, label
        self.add_font("Sans", "", os.path.join(FONTS, "DejaVuSans.ttf"))
        self.add_font("Sans", "B", os.path.join(FONTS, "DejaVuSans-Bold.ttf"))
        self.add_font("Serif", "B", os.path.join(FONTS, "DejaVuSerif-Bold.ttf"))
        self.set_auto_page_break(True, 18)
        self.set_margins(14, 14, 14)
        self.set_title(f"Current Affairs {label}")
        self.set_author("Roz Current Affairs")

    def header(self):
        if self.page_no() == 1:
            return
        self.set_font("Sans", "B", 8)
        self.set_text_color(*SOFT)
        self.cell(0, 6, f"Roz Current Affairs  ·  {self.label}", align="L", **NL)
        self.set_draw_color(*INK)
        self.line(14, self.get_y(), 196, self.get_y())
        self.ln(3)

    def footer(self):
        self.set_y(-13)
        self.set_font("Sans", "", 8)
        self.set_text_color(*SOFT)
        host = self.site.replace("https://", "")
        self.cell(0, 6, f"Free daily PDF + quiz: {host}   ·   Share with your study group on WhatsApp   ·   Page {self.page_no()}",
                  align="C", link=self.site)

    def masthead(self, title, sub):
        self.set_fill_color(*INK)
        self.rect(0, 0, 210, 34, "F")
        self.set_fill_color(*SAFF)
        self.rect(0, 34, 210, 2.2, "F")
        self.set_xy(14, 8)
        self.set_text_color(255, 250, 240)
        self.set_font("Serif", "B", 22)
        self.cell(0, 10, title, **NL)
        self.set_x(14)
        self.set_font("Sans", "", 9.5)
        self.set_text_color(242, 165, 65)
        self.cell(0, 6, sub, **NL)
        self.set_y(42)

    def section(self, label, color=NAVY):
        if self.get_y() > 250:
            self.add_page()
        self.ln(2)
        self.set_fill_color(*color)
        self.set_text_color(255, 255, 255)
        self.set_font("Sans", "B", 10.5)
        self.cell(0, 7.5, "  " + label.upper(), fill=True, **NL)
        self.ln(2)

    def story(self, it, n=None):
        if self.get_y() > 262:
            self.add_page()
        self.set_text_color(*SOFT)
        self.set_font("Sans", "B", 7.5)
        self.multi_cell(0, 4, it["org"].upper(), **NL)
        self.set_text_color(*INK)
        self.set_font("Serif", "B", 11)
        self.multi_cell(0, 5.4, (f"{n}. " if n else "") + it["title"], **NL)
        self.set_font("Sans", "", 9.5)
        summary = it["summary"]
        if not it["title"].endswith("…") and summary.startswith(it["title"]):
            summary = summary[len(it["title"]):].strip()
        if summary:
            self.multi_cell(0, 4.9, summary, **NL)
        for p in it.get("points", []):
            self.set_x(18)
            self.multi_cell(0, 4.7, "•  " + p, **NL)
        self.set_text_color(*GREEN)
        self.set_font("Sans", "", 7.5)
        src = (f"Source: {it.get('via') or 'news report'} · text adapted from Wikipedia (CC BY-SA 4.0)" if it.get("wiki")
               else f"Source: {it.get('via')} press release")
        self.cell(0, 5, src + "  ↗", link=it["url"], **NL)
        self.set_draw_color(230, 218, 194)
        self.line(14, self.get_y() + 1, 196, self.get_y() + 1)
        self.ln(3)


COLORS = {"economy": GREEN, "intl": (47, 111, 174), "defence": (91, 95, 42), "science": (123, 63, 160),
          "environment": (46, 139, 60), "health": (192, 57, 43), "agri": (154, 107, 18), "infra": (61, 90, 108),
          "awards": (184, 134, 11), "sports": SAFF, "misc": (107, 93, 75), "world": (47, 111, 174)}


def day_pdf(dg, path, site):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    pdf = Doc(site, dg["nice"])
    pdf.add_page()
    pdf.masthead(f"Current Affairs · {dg['nice']}", "UPSC · SSC · Banking · Railways · State PSC · Defence   |   Roz Current Affairs")
    pdf.set_fill_color(255, 241, 223)
    pdf.set_draw_color(*SAFF)
    pdf.set_text_color(*INK)
    pdf.set_font("Serif", "B", 12)
    pdf.cell(0, 8, "  Top 5 in 60 seconds", border="LTR", fill=True, **NL)
    pdf.set_font("Sans", "", 9.5)
    for n, it in enumerate(dg["top5"], 1):
        pdf.multi_cell(0, 5.2, f"  {n}.  {it['title']}", border="LR", fill=True, **NL)
    pdf.cell(0, 2, "", border="LBR", fill=True, **NL)
    pdf.ln(3)
    for s in dg["sections"]:
        pdf.section(s["label"], COLORS.get(s["key"], NAVY))
        for it in s["items"]:
            pdf.story(it)
    if dg["quiz"]:
        pdf.add_page()
        pdf.section(f"Quiz: {len(dg['quiz'])} questions", SAFF)
        pdf.set_text_color(*INK)
        for n, q in enumerate(dg["quiz"], 1):
            if pdf.get_y() > 245:
                pdf.add_page()
            if q.get("ctx"):
                pdf.set_font("Sans", "", 7.5)
                pdf.set_text_color(*SOFT)
                pdf.multi_cell(0, 4, "News: " + q["ctx"], **NL)
                pdf.set_text_color(*INK)
            pdf.set_font("Sans", "B", 9.5)
            pdf.multi_cell(0, 5, f"Q{n}. {q['q']}", **NL)
            pdf.set_font("Sans", "", 9.5)
            for i, o in enumerate(q["o"]):
                pdf.set_x(20)
                pdf.multi_cell(0, 4.8, f"({'abcd'[i]}) {o}", **NL)
            pdf.ln(2)
        pdf.set_font("Sans", "B", 9.5)
        pdf.set_text_color(*GREEN)
        pdf.multi_cell(0, 5.5, "Answer key:  " + "   ".join(f"{n}-{'abcd'[q['a']]}" for n, q in enumerate(dg["quiz"], 1)), **NL)
        pdf.set_text_color(*SOFT)
        pdf.set_font("Sans", "", 8.5)
        pdf.cell(0, 6, f"Play this quiz online and challenge friends: {site}/{dg['date']}/#quiz", link=f"{site}/{dg['date']}/#quiz", **NL)
    pdf.output(path)


def month_pdf(month, days, path, site):
    import datetime as dt
    label = dt.date.fromisoformat(month + "-01").strftime("%B %Y")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    pdf = Doc(site, label)
    pdf.add_page()
    pdf.masthead(f"Current Affairs · {label}", f"Monthly compilation: top stories of {len(days)} days   |   Roz Current Affairs")
    for dg in days:
        pdf.section(dg["nice"], NAVY)
        for n, it in enumerate(dg["top5"], 1):
            pdf.story(it, n)
    pdf.output(path)
