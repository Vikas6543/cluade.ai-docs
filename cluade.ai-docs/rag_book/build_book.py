"""Render the RAG with LangChain book (content/*.md, custom markup) to a PDF."""
import os
import re
import sys
import glob
import keyword

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Flowable, Frame, KeepTogether,
                                NextPageTemplate, PageBreak, PageTemplate, Paragraph,
                                Spacer, Table, TableStyle, XPreformatted, CondPageBreak)
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.lib.fonts import addMapping

HERE = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(HERE, "content")
OUT = os.path.join(HERE, "RAG_with_LangChain_Complete_Guide.pdf")

TITLE = "Retrieval-Augmented Generation with LangChain"
SUBTITLE = "From Beginner to Expert: The Complete Guide"

# ---------------------------------------------------------------- fonts
FONTS = r"C:\Windows\Fonts"


def reg(family, r, b, i, bi):
    pdfmetrics.registerFont(TTFont(family, os.path.join(FONTS, r)))
    pdfmetrics.registerFont(TTFont(family + "-B", os.path.join(FONTS, b)))
    pdfmetrics.registerFont(TTFont(family + "-I", os.path.join(FONTS, i)))
    pdfmetrics.registerFont(TTFont(family + "-BI", os.path.join(FONTS, bi)))
    addMapping(family, 0, 0, family)
    addMapping(family, 1, 0, family + "-B")
    addMapping(family, 0, 1, family + "-I")
    addMapping(family, 1, 1, family + "-BI")


reg("Body", "segoeui.ttf", "segoeuib.ttf", "segoeuii.ttf", "segoeuiz.ttf")
reg("Serif", "georgia.ttf", "georgiab.ttf", "georgiai.ttf", "georgiaz.ttf")
reg("Mono", "consola.ttf", "consolab.ttf", "consolai.ttf", "consolaz.ttf")
pdfmetrics.registerFont(TTFont("Light", os.path.join(FONTS, "segoeuil.ttf")))

# ---------------------------------------------------------------- palette
INK = colors.HexColor("#1F2933")
MUTED = colors.HexColor("#5F6B7A")
ACCENT = colors.HexColor("#0F6E6E")       # teal
ACCENT_DARK = colors.HexColor("#0B3B47")
ACCENT_LIGHT = colors.HexColor("#E3F1F0")
RULE = colors.HexColor("#CBD5DC")
CODE_BG = colors.HexColor("#F5F7F9")
CODE_BORDER = colors.HexColor("#DDE3E8")

CALLOUTS = {
    "NOTE": ("Note", colors.HexColor("#2F6FB0"), colors.HexColor("#EAF2FB")),
    "TIP": ("Tip", colors.HexColor("#2E8B57"), colors.HexColor("#EAF6EF")),
    "WARNING": ("Warning", colors.HexColor("#C0562B"), colors.HexColor("#FCEFE8")),
    "KEY": ("Key Concept", ACCENT, ACCENT_LIGHT),
    "ANALOGY": ("Analogy", colors.HexColor("#7A4FB0"), colors.HexColor("#F2ECFA")),
}

# ---------------------------------------------------------------- styles
PAGE_W, PAGE_H = A4
LM = RM = 22 * mm
TM, BM = 24 * mm, 25 * mm
TEXT_W = PAGE_W - LM - RM

S = {}
S["body"] = ParagraphStyle("body", fontName="Body", fontSize=10, leading=15.2,
                           textColor=INK, alignment=TA_JUSTIFY, spaceAfter=7)
S["h2"] = ParagraphStyle("h2", fontName="Serif-B", fontSize=15.5, leading=20,
                         textColor=ACCENT_DARK, spaceBefore=16, spaceAfter=8)
S["h3"] = ParagraphStyle("h3", fontName="Body-B", fontSize=11.5, leading=15,
                         textColor=ACCENT, spaceBefore=11, spaceAfter=5)
S["bullet"] = ParagraphStyle("bullet", parent=S["body"], leftIndent=16,
                             bulletIndent=5, spaceAfter=3.5, alignment=TA_LEFT)
S["code"] = ParagraphStyle("code", fontName="Mono", fontSize=8.3, leading=11.2,
                           textColor=INK, backColor=CODE_BG, borderColor=CODE_BORDER,
                           borderWidth=0.6, borderPadding=(7, 8, 7, 8),
                           leftIndent=8, rightIndent=8, spaceBefore=9, spaceAfter=13)
S["codelabel"] = ParagraphStyle("codelabel", fontName="Body-B", fontSize=7,
                                textColor=MUTED, leading=9, spaceBefore=4,
                                spaceAfter=-6, leftIndent=0)
S["cell"] = ParagraphStyle("cell", fontName="Body", fontSize=8.8, leading=11.8,
                           textColor=INK)
S["cellh"] = ParagraphStyle("cellh", parent=S["cell"], fontName="Body-B",
                            textColor=colors.white)
S["callout_t"] = ParagraphStyle("callout_t", fontName="Body-B", fontSize=8.5,
                                leading=11, spaceAfter=3)
S["callout"] = ParagraphStyle("callout", fontName="Body", fontSize=9.4,
                              leading=13.8, textColor=INK)
S["toc0"] = ParagraphStyle("toc0", fontName="Serif-B", fontSize=12, leading=16,
                           textColor=ACCENT_DARK, spaceBefore=10, spaceAfter=2)
S["toc1"] = ParagraphStyle("toc1", fontName="Body-B", fontSize=10, leading=14,
                           leftIndent=10, textColor=INK, spaceBefore=4)
S["toc2"] = ParagraphStyle("toc2", fontName="Body", fontSize=8.8, leading=11.5,
                           leftIndent=26, textColor=MUTED)
S["front_h"] = ParagraphStyle("front_h", fontName="Serif-B", fontSize=24, leading=30,
                              textColor=ACCENT_DARK, spaceAfter=16)

# ---------------------------------------------------------------- inline markup
KW = set(keyword.kwlist) | {"self", "None", "True", "False", "async", "await"}


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def inline(text):
    parts = re.split(r"(`[^`]+`)", text)
    out = []
    for p in parts:
        if len(p) > 1 and p.startswith("`") and p.endswith("`"):
            out.append('<font name="Mono" size="8.8" color="#A3305A">%s</font>'
                       % esc(p[1:-1]))
        else:
            p = esc(p)
            p = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", p)
            p = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", p)
            p = re.sub(r"(https?://[^\s<)]+[^\s<).,;])",
                       r'<link href="\1" color="#0F6E6E">\1</link>', p)
            out.append(p)
    return "".join(out)


# ---------------------------------------------------------------- code highlighting
PY_TOKEN = re.compile(
    r'(?P<com>#[^\n]*)'
    r'|(?P<str>[rbfuRBFU]{0,2}("""[\s\S]*?"""|\'\'\'[\s\S]*?\'\'\'|"[^"\n]*"|\'[^\'\n]*\'))'
    r'|(?P<dec>@[\w.]+)'
    r'|(?P<num>\b\d+(\.\d+)?\b)'
    r'|(?P<word>\b[A-Za-z_]\w*\b)')


def hl_python(code):
    out, pos = [], 0
    prev_word = ""
    for m in PY_TOKEN.finditer(code):
        out.append(esc(code[pos:m.start()]))
        tok = m.group(0)
        if m.group("com"):
            out.append('<font color="#6A7B88"><i>%s</i></font>' % esc(tok))
        elif m.group("str"):
            out.append('<font color="#2E7D32">%s</font>' % esc(tok))
        elif m.group("dec"):
            out.append('<font color="#9C5D00">%s</font>' % esc(tok))
        elif m.group("num"):
            out.append('<font color="#B5651D">%s</font>' % esc(tok))
        else:
            if tok in KW:
                out.append('<font color="#7B30A8"><b>%s</b></font>' % tok)
            elif prev_word in ("def", "class"):
                out.append('<font color="#1F5FA8"><b>%s</b></font>' % tok)
            else:
                out.append(tok)
            prev_word = tok
            pos = m.end()
            continue
        prev_word = ""
        pos = m.end()
    out.append(esc(code[pos:]))
    return "".join(out)


def hl_bash(code):
    lines = []
    for ln in code.split("\n"):
        s = ln.lstrip()
        if s.startswith("#"):
            lines.append('<font color="#6A7B88"><i>%s</i></font>' % esc(ln))
        else:
            m = re.match(r"(\s*)(\$ )?(\S+)(.*)", ln)
            if m and m.group(3) and "=" not in m.group(3):
                lines.append(esc(m.group(1) + (m.group(2) or "")) +
                             '<font color="#1F5FA8"><b>%s</b></font>' % esc(m.group(3)) +
                             esc(m.group(4)))
            else:
                lines.append(esc(ln))
    return "\n".join(lines)


def wrap_code(code, width=96):
    out = []
    for ln in code.split("\n"):
        while len(ln) > width:
            cut = ln.rfind(" ", 0, width)
            if cut < width // 2:
                cut = width
            out.append(ln[:cut])
            ln = "    " + ln[cut:].lstrip()
        out.append(ln)
    return "\n".join(out)


def code_block(code, lang):
    code = wrap_code(code.expandtabs(4).rstrip("\n"))
    if lang in ("python", "py"):
        body = hl_python(code)
    elif lang in ("bash", "sh", "shell", "console"):
        body = hl_bash(code)
    else:
        body = esc(code)
    flows = []
    label = {"python": "PYTHON", "bash": "TERMINAL", "json": "JSON", "text": "",
             "yaml": "YAML", "sql": "SQL", "dockerfile": "DOCKERFILE",
             "toml": "TOML"}.get(lang, lang.upper())
    para = XPreformatted(body, S["code"])
    if label:
        lab = Paragraph(label, S["codelabel"])
        n = code.count("\n") + 1
        if n < 30:
            return [KeepTogether([lab, para])]
        return [lab, para]
    return [para]


# ---------------------------------------------------------------- flowables
class FlowDiagram(Flowable):
    """Rows of rounded boxes connected by arrows."""

    def __init__(self, rows):
        super().__init__()
        self.rows = rows
        self.box_h = 30
        self.gap_y = 16

    def wrap(self, aw, ah):
        self.aw = min(aw, TEXT_W)
        n = len(self.rows)
        self.height = n * self.box_h + (n - 1) * self.gap_y + 24
        return self.aw, self.height

    def _fit(self, c, text, w):
        size = 8.6
        words = text.split()
        while size > 6.2:
            lines, cur = [], ""
            for wd in words:
                t = (cur + " " + wd).strip()
                if pdfmetrics.stringWidth(t, "Body-B", size) <= w - 8:
                    cur = t
                else:
                    if cur:
                        lines.append(cur)
                    cur = wd
            lines.append(cur)
            if len(lines) <= 2 and all(
                    pdfmetrics.stringWidth(l, "Body-B", size) <= w - 6 for l in lines):
                return size, lines
            size -= 0.4
        return size, lines[:2]

    def draw(self):
        c = self.canv
        arrow = 20
        y_top = self.height - 12
        fills = [ACCENT_LIGHT, colors.HexColor("#EAF2FB")]
        # backdrop
        c.setFillColor(colors.HexColor("#FAFBFC"))
        c.setStrokeColor(RULE)
        c.setLineWidth(0.5)
        c.roundRect(0, 0, self.aw, self.height, 6, fill=1, stroke=1)
        for ri, row in enumerate(self.rows):
            n = len(row)
            pad = 14
            bw = (self.aw - 2 * pad - (n - 1) * arrow) / n
            bw = min(bw, 150)
            total = n * bw + (n - 1) * arrow
            x = (self.aw - total) / 2
            y = y_top - (ri + 1) * self.box_h - ri * self.gap_y
            for bi, label in enumerate(row):
                c.setFillColor(fills[ri % 2] if 0 < bi < n - 1 else
                               (ACCENT if bi == 0 and ri == 0 else
                                ACCENT_DARK if bi == n - 1 and ri == len(self.rows) - 1
                                else fills[ri % 2]))
                strong = (bi == 0 and ri == 0) or (
                    bi == n - 1 and ri == len(self.rows) - 1)
                c.setStrokeColor(ACCENT)
                c.setLineWidth(0.9)
                c.roundRect(x, y, bw, self.box_h, 5, fill=1, stroke=1)
                size, lines = self._fit(c, label, bw)
                c.setFillColor(colors.white if strong else ACCENT_DARK)
                c.setFont("Body-B", size)
                lh = size + 1.5
                ty = y + self.box_h / 2 + (len(lines) - 1) * lh / 2 - size * 0.35
                for l in lines:
                    c.drawCentredString(x + bw / 2, ty, l)
                    ty -= lh
                if bi < n - 1:
                    ax = x + bw + 3
                    ay = y + self.box_h / 2
                    c.setStrokeColor(MUTED)
                    c.setLineWidth(1.1)
                    c.line(ax, ay, ax + arrow - 8, ay)
                    c.setFillColor(MUTED)
                    p = c.beginPath()
                    p.moveTo(ax + arrow - 5, ay)
                    p.lineTo(ax + arrow - 10, ay + 3.2)
                    p.lineTo(ax + arrow - 10, ay - 3.2)
                    p.close()
                    c.drawPath(p, fill=1, stroke=0)
                x += bw + arrow
            if ri < len(self.rows) - 1:
                # connector down to next row
                c.setStrokeColor(RULE)
                c.setDash(2, 2)
                c.setLineWidth(0.8)
                c.line(self.aw / 2, y - 2, self.aw / 2, y - self.gap_y + 2)
                c.setDash()


class ChapterHeading(Flowable):
    def __init__(self, label, title, toc_text, key):
        super().__init__()
        self.label, self.title, self.toc_text, self.key = label, title, toc_text, key

    def wrap(self, aw, ah):
        self.aw = aw
        self.p = Paragraph(esc(self.title), ParagraphStyle(
            "cht", fontName="Serif-B", fontSize=26, leading=32, textColor=ACCENT_DARK))
        _, h = self.p.wrap(aw, ah)
        self.ph = h
        self.height = 70 + h + 26
        return aw, self.height

    def draw(self):
        c = self.canv
        c.setFillColor(ACCENT)
        c.rect(0, self.height - 6, 46, 6, fill=1, stroke=0)
        c.setFont("Body-B", 11)
        c.setFillColor(ACCENT)
        c.drawString(0, self.height - 32, self.label.upper())
        self.p.drawOn(c, 0, self.height - 50 - self.ph)
        c.setStrokeColor(RULE)
        c.setLineWidth(0.8)
        c.line(0, 8, self.aw, 8)


class PartPage(Flowable):
    def __init__(self, num, title, blurb):
        super().__init__()
        self.num, self.title, self.blurb = num, title, blurb

    def wrap(self, aw, ah):
        self.aw, self.ah = aw, ah
        return aw, ah - 2

    def draw(self):
        c = self.canv
        c.saveState()
        # full-bleed band in page coordinates
        c.translate(-LM, -BM)
        c.setFillColor(ACCENT_DARK)
        c.rect(0, PAGE_H * 0.38, PAGE_W, PAGE_H * 0.34, fill=1, stroke=0)
        c.setFillColor(ACCENT)
        c.rect(0, PAGE_H * 0.38, PAGE_W, 5, fill=1, stroke=0)
        c.setFillColor(colors.HexColor("#8FD3CF"))
        c.setFont("Body-B", 14)
        c.drawString(LM + 10, PAGE_H * 0.64,
                     "PART %s" % self.num if self.num else "REFERENCE")
        c.setFillColor(colors.white)
        c.setFont("Serif-B", 32)
        c.drawString(LM + 10, PAGE_H * 0.57, self.title)
        p = Paragraph(esc(self.blurb), ParagraphStyle(
            "pb", fontName="Light", fontSize=12, leading=18,
            textColor=colors.HexColor("#D7ECEA")))
        w, h = p.wrap(PAGE_W - 2 * LM - 20, 200)
        p.drawOn(c, LM + 10, PAGE_H * 0.54 - h)
        c.restoreState()


# ---------------------------------------------------------------- document
class BookDoc(BaseDocTemplate):
    def __init__(self, fn, **kw):
        super().__init__(fn, pagesize=A4, leftMargin=LM, rightMargin=RM,
                         topMargin=TM, bottomMargin=BM, title=TITLE,
                         author="RAG with LangChain", subject=SUBTITLE, **kw)
        frame = Frame(LM, BM, TEXT_W, PAGE_H - TM - BM, id="f", leftPadding=0,
                      rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates([
            PageTemplate("cover", [frame], onPage=draw_cover),
            PageTemplate("front", [frame], onPage=draw_front),
            PageTemplate("plain", [frame], onPage=lambda c, d: None),
            PageTemplate("body", [frame], onPage=draw_body),
        ])
        self.cur_chapter = ""
        self.seq = 0

    def afterFlowable(self, f):
        if isinstance(f, ChapterHeading):
            self.cur_chapter = f.label + "  |  " + f.title
            self.canv.bookmarkPage(f.key)
            self.canv.addOutlineEntry(f.label + ": " + f.title, f.key, level=1,
                                      closed=True)
            self.notify("TOCEntry", (1, "%s: %s" % (f.label, esc(f.title)),
                                     self.page, f.key))
        elif isinstance(f, PartPage):
            key = "part%s" % (f.num or "app")
            self.cur_chapter = ""
            label = ("Part %s - %s" % (f.num, f.title)) if f.num else f.title
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(label, key, level=0)
            self.notify("TOCEntry", (0, esc(label), self.page, key))
        elif isinstance(f, Paragraph) and getattr(f, "_toc", None):
            lvl, text, key = f._toc
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(text, key, level=lvl, closed=True)
            if lvl == 2:
                self.notify("TOCEntry", (2, esc(text), self.page, key))
            if lvl == 0:
                self.notify("TOCEntry", (0, esc(text), self.page, key))


def draw_cover(c, doc):
    c.saveState()
    c.setFillColor(ACCENT_DARK)
    c.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)
    # decorative network of nodes (documents -> vectors -> answer)
    import random
    rnd = random.Random(7)
    pts = [(rnd.uniform(40, PAGE_W - 40), rnd.uniform(PAGE_H * 0.08, PAGE_H * 0.42))
           for _ in range(46)]
    c.setStrokeColor(colors.HexColor("#1E6B73"))
    c.setLineWidth(0.6)
    for i, a in enumerate(pts):
        for b in pts[i + 1:]:
            if (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 < 95 ** 2:
                c.line(a[0], a[1], b[0], b[1])
    for x, y in pts:
        c.setFillColor(colors.HexColor("#3FB6AE"))
        c.circle(x, y, rnd.uniform(1.8, 4.2), fill=1, stroke=0)
    c.setFillColor(ACCENT)
    c.rect(0, PAGE_H * 0.47, PAGE_W, 6, fill=1, stroke=0)
    c.setFillColor(colors.HexColor("#8FD3CF"))
    c.setFont("Body-B", 13)
    c.drawString(LM + 6, PAGE_H * 0.83, "THE COMPLETE GUIDE  |  2026 EDITION")
    c.setFillColor(colors.white)
    c.setFont("Serif-B", 38)
    c.drawString(LM + 6, PAGE_H * 0.75, "Retrieval-Augmented")
    c.drawString(LM + 6, PAGE_H * 0.75 - 46, "Generation")
    c.setFont("Serif", 30)
    c.setFillColor(colors.HexColor("#BFE6E3"))
    c.drawString(LM + 6, PAGE_H * 0.75 - 92, "with LangChain")
    c.setFont("Light", 15)
    c.setFillColor(colors.HexColor("#D7ECEA"))
    c.drawString(LM + 6, PAGE_H * 0.55,
                 "From beginner fundamentals to production-grade, agentic RAG")
    c.setFont("Body", 10.5)
    c.drawString(LM + 6, PAGE_H * 0.515,
                 "LangChain 1.x  -  LangGraph  -  LangSmith  -  Vector Databases  -  "
                 "Evaluation")
    c.restoreState()


def draw_front(c, doc):
    c.saveState()
    c.setFont("Body", 8.5)
    c.setFillColor(MUTED)
    c.drawCentredString(PAGE_W / 2, BM - 12, roman(doc.page))
    c.restoreState()


def roman(n):
    vals = [(10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")]
    s = ""
    for v, r in vals:
        while n >= v:
            s += r
            n -= v
    return s


def draw_body(c, doc):
    c.saveState()
    c.setStrokeColor(RULE)
    c.setLineWidth(0.5)
    c.line(LM, PAGE_H - TM + 10, PAGE_W - RM, PAGE_H - TM + 10)
    c.setFont("Body", 7.8)
    c.setFillColor(MUTED)
    c.drawString(LM, PAGE_H - TM + 15, "RAG WITH LANGCHAIN")
    if doc.cur_chapter:
        c.drawRightString(PAGE_W - RM, PAGE_H - TM + 15, doc.cur_chapter[:95])
    c.setFillColor(ACCENT)
    c.setFont("Body-B", 9)
    c.drawCentredString(PAGE_W / 2, BM - 24, str(doc.page))
    c.restoreState()


# ---------------------------------------------------------------- parser
def parse_table(lines):
    rows = []
    for ln in lines:
        ln = ln.strip()
        if re.match(r"^\|?\s*:?-{2,}", ln):
            continue
        cells = [x.strip() for x in ln.strip("|").split("|")]
        rows.append(cells)
    ncol = max(len(r) for r in rows)
    rows = [r + [""] * (ncol - len(r)) for r in rows]
    # column widths proportional to content length (clamped)
    lens = [max(min(len(r[i]), 60) for r in rows) + 6 for i in range(ncol)]
    tot = sum(lens)
    widths = [TEXT_W * l / tot for l in lens]
    data = []
    for ri, r in enumerate(rows):
        st = S["cellh"] if ri == 0 else S["cell"]
        data.append([Paragraph(inline(x), st) for x in r])
    t = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
    ts = [
        ("BACKGROUND", (0, 0), (-1, 0), ACCENT_DARK),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LINEBELOW", (0, 0), (-1, -1), 0.4, RULE),
        ("BOX", (0, 0), (-1, -1), 0.6, RULE),
        ("TOPPADDING", (0, 0), (-1, -1), 4.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]
    for i in range(1, len(data)):
        if i % 2 == 0:
            ts.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#F4F8F8")))
    t.setStyle(TableStyle(ts))
    return [Spacer(1, 4), t, Spacer(1, 10)]


def callout(kind, text):
    label, col, bg = CALLOUTS.get(kind, CALLOUTS["NOTE"])
    title = Paragraph(label.upper(), ParagraphStyle("ct", parent=S["callout_t"],
                                                    textColor=col))
    body = []
    for chunk in text:
        if chunk.startswith("- "):
            body.append(Paragraph(inline(chunk[2:]), ParagraphStyle(
                "cb", parent=S["callout"], leftIndent=12, bulletIndent=2),
                bulletText="\u2022"))
        else:
            body.append(Paragraph(inline(chunk), S["callout"]))
    t = Table([[[title] + body]], colWidths=[TEXT_W])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("LINEBEFORE", (0, 0), (0, -1), 3.5, col),
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
    ]))
    return [Spacer(1, 4), t, Spacer(1, 10)]


def parse_file(path, story, chap_idx):
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().replace("\r\n", "\n").split("\n")
    i = 0
    para = []
    sec_count = 0

    def flush():
        if para:
            story.append(Paragraph(inline(" ".join(x.strip() for x in para)),
                                   S["body"]))
            para.clear()

    while i < len(lines):
        ln = lines[i]
        s = ln.strip()
        if s.startswith("```"):
            flush()
            lang = s[3:].strip().lower()
            j = i + 1
            buf = []
            while j < len(lines) and not lines[j].strip().startswith("```"):
                buf.append(lines[j])
                j += 1
            i = j + 1
            if lang == "flow":
                rows = [[b.strip() for b in r.split("->") if b.strip()]
                        for r in buf if r.strip()]
                if rows:
                    story.append(Spacer(1, 4))
                    story.append(FlowDiagram(rows))
                    story.append(Spacer(1, 12))
            else:
                story.extend(code_block("\n".join(buf), lang))
            continue
        if s.startswith("# "):
            flush()
            m = re.match(r"#\s+(Chapter\s+\d+|Appendix\s+[A-Z])\s*[:.-]\s*(.+)", s)
            if m:
                label, title = m.group(1), m.group(2).strip()
            else:
                label, title = "Chapter", s[2:].strip()
            story.append(ChapterHeading(label, title, title, "ch%d" % chap_idx))
            i += 1
            continue
        if s.startswith("### "):
            flush()
            p = Paragraph(inline(s[4:]), S["h3"])
            story.append(CondPageBreak(60))
            story.append(p)
            i += 1
            continue
        if s.startswith("## "):
            flush()
            sec_count += 1
            text = s[3:].strip()
            p = Paragraph(inline(text), S["h2"])
            p._toc = (2, re.sub(r"[`*]", "", text), "ch%d_s%d" % (chap_idx, sec_count))
            story.append(CondPageBreak(90))
            story.append(p)
            i += 1
            continue
        if s.startswith(">"):
            flush()
            blk = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                blk.append(lines[i].strip()[1:].strip())
                i += 1
            kind = "NOTE"
            m = re.match(r"\[!(\w+)\]\s*(.*)", blk[0]) if blk else None
            if m:
                kind = m.group(1).upper()
                blk[0] = m.group(2)
            chunks, cur = [], []
            for b in blk:
                if not b:
                    if cur:
                        chunks.append(" ".join(cur))
                        cur = []
                elif b.startswith("- ") or re.match(r"\d+\.\s", b):
                    if cur:
                        chunks.append(" ".join(cur))
                        cur = []
                    chunks.append("- " + re.sub(r"^(- |\d+\.\s)", "", b))
                else:
                    cur.append(b)
            if cur:
                chunks.append(" ".join(cur))
            story.extend(callout(kind, chunks))
            continue
        if s.startswith("|"):
            flush()
            blk = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                blk.append(lines[i])
                i += 1
            story.extend(parse_table(blk))
            continue
        if re.match(r"^[-*]\s+", s):
            flush()
            while i < len(lines) and re.match(r"^\s*[-*]\s+", lines[i]):
                txt = re.sub(r"^\s*[-*]\s+", "", lines[i])
                i += 1
                while (i < len(lines) and lines[i].startswith("  ") and
                       lines[i].strip() and not re.match(r"^\s*([-*]|\d+\.)\s",
                                                         lines[i])):
                    txt += " " + lines[i].strip()
                    i += 1
                story.append(Paragraph(inline(txt), S["bullet"],
                                       bulletText="\u2022"))
            story.append(Spacer(1, 4))
            continue
        if re.match(r"^\d+\.\s+", s):
            flush()
            while i < len(lines) and re.match(r"^\s*\d+\.\s+", lines[i]):
                m = re.match(r"^\s*(\d+)\.\s+(.*)", lines[i])
                num, txt = m.group(1), m.group(2)
                i += 1
                while (i < len(lines) and lines[i].startswith("  ") and
                       lines[i].strip() and not re.match(r"^\s*([-*]|\d+\.)\s",
                                                         lines[i])):
                    txt += " " + lines[i].strip()
                    i += 1
                story.append(Paragraph(inline(txt), ParagraphStyle(
                    "num", parent=S["bullet"], leftIndent=20),
                    bulletText=num + "."))
            story.append(Spacer(1, 4))
            continue
        if not s:
            flush()
            i += 1
            continue
        if re.match(r"^-{3,}$", s):
            flush()
            i += 1
            continue
        para.append(ln)
        i += 1
    flush()


# ---------------------------------------------------------------- front matter
PARTS = {
    "ch01": ("I", "Foundations",
             "What large language models can and cannot do, why retrieval changes "
             "everything, and the LangChain toolkit you will use throughout the book."),
    "ch05": ("II", "Building Blocks",
             "Loading, splitting, embedding, storing and retrieving documents - every "
             "component of a RAG pipeline, culminating in your first complete app."),
    "ch11": ("III", "Intermediate RAG",
             "Prompting for grounded answers, conversational memory, advanced retrieval "
             "techniques, query construction and routing."),
    "ch15": ("IV", "Advanced RAG",
             "Agentic and self-correcting RAG with LangGraph, knowledge graphs, "
             "multimodal retrieval, and rigorous evaluation."),
    "ch20": ("V", "Production",
             "Making RAG fast, cheap, secure and observable - then building a complete "
             "enterprise capstone project."),
    "appA": ("", "Appendices",
             "Cheat sheet, glossary, troubleshooting guide and further learning."),
}


def front_matter(story):
    with open(os.path.join(HERE, "front.md"), encoding="utf-8") as fh:
        txt = fh.read()
    blocks = txt.split("\n# ")
    for bi, b in enumerate(blocks):
        b = b.lstrip("# ").strip()
        title, _, rest = b.partition("\n")
        story.append(Paragraph(esc(title), S["front_h"]))
        tmp = os.path.join(HERE, "_tmp_front.md")
        with open(tmp, "w", encoding="utf-8") as fh:
            fh.write(rest)
        parse_file(tmp, story, 1000 + bi)
        os.remove(tmp)
        story.append(PageBreak())


def build():
    files = sorted(glob.glob(os.path.join(CONTENT, "ch*.md"))) + \
        sorted(glob.glob(os.path.join(CONTENT, "app*.md")))
    if not files:
        sys.exit("no content")
    doc = BookDoc(OUT)
    story = [NextPageTemplate("front"), PageBreak()]
    if os.path.exists(os.path.join(HERE, "front.md")):
        front_matter(story)
    toc = TableOfContents()
    toc.levelStyles = [S["toc0"], S["toc1"], S["toc2"]]
    toc.dotsMinLevel = 1
    story.append(Paragraph("Contents", S["front_h"]))
    story.append(toc)
    for idx, f in enumerate(files):
        base = os.path.splitext(os.path.basename(f))[0]
        if base in PARTS:
            num, title, blurb = PARTS[base]
            story.append(NextPageTemplate("plain"))
            story.append(PageBreak())
            if num:
                story.append(PartPage(num, title, blurb))
            else:
                pp = PartPage("", title, blurb)
                story.append(pp)
            story.append(NextPageTemplate("body"))
        else:
            story.append(NextPageTemplate("body"))
        story.append(PageBreak())
        parse_file(f, story, idx)
    doc.multiBuild(story)
    print("wrote", OUT)


if __name__ == "__main__":
    build()
