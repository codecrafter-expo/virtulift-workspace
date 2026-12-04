# -*- coding: utf-8 -*-
"""The Word edition, converted from the same freedom-plan.html the PDF is built
from, so the two can never drift apart. Fonts are the ones Word ships with, so
it looks right on any Windows machine without installing anything."""

import io, os, re, sys
from html.parser import HTMLParser

import docx
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))

INK = RGBColor(0x14, 0x37, 0x2B)
BRASS = RGBColor(0x9A, 0x7B, 0x3F)
BLOOD = RGBColor(0x8C, 0x2F, 0x23)
MUTE = RGBColor(0x6B, 0x69, 0x60)
TEXT = RGBColor(0x1C, 0x1B, 0x19)
GREY = RGBColor(0x4A, 0x48, 0x42)

SERIF, UI, NUM = "Georgia", "Segoe UI", "Consolas"
SH_INK, SH_BRASS = "14372B", "9A7B3F"
FOOTER = ("THE BUILD-AND-OWN PLAN   \u00b7   New York City   \u00b7   "
          "Comp bands and postings as compiled December 2026 \u2014 "
          "verify against live listings before relying on them")
SH_BOX, SH_WARN, SH_GOLD = "F1F4EF", "FBF3F2", "FCF8EF"
SH_TOT, SH_LEFT, SH_RIGHT = "EEF1EC", "FBF3F2", "F2F6F2"


# --------------------------------------------------------------------- DOM --
class Node(object):
    __slots__ = ("tag", "cls", "kids")

    def __init__(self, tag, cls=""):
        self.tag, self.cls, self.kids = tag, cls, []

    def has(self, c):
        return c in self.cls.split()

    def text(self):
        out = []
        for k in self.kids:
            out.append(k if isinstance(k, str) else k.text())
        return "".join(out)


VOID = {"br", "hr", "img", "meta", "link", "input"}


class Builder(HTMLParser):
    def __init__(self):
        HTMLParser.__init__(self, convert_charrefs=True)
        self.root = Node("root")
        self.stack = [self.root]
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if self.skip or tag in ("svg", "style", "head", "script"):
            if tag not in VOID:          # void tags never send an end tag
                self.skip += 1
            return
        if tag in VOID:
            self.stack[-1].kids.append(Node(tag))
            return
        n = Node(tag, dict(attrs).get("class", ""))
        self.stack[-1].kids.append(n)
        self.stack.append(n)

    def handle_endtag(self, tag):
        if self.skip:
            self.skip -= 1
            return
        if tag in VOID:
            return
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                return

    def handle_data(self, data):
        if not self.skip:
            self.stack[-1].kids.append(data)


# ------------------------------------------------------------------ helpers -
def shade(cell_or_par, hexcolor):
    el = cell_or_par._tc if hasattr(cell_or_par, "_tc") else cell_or_par._p
    pr = el.find(qn("w:tcPr")) if hasattr(cell_or_par, "_tc") else el.get_or_add_pPr()
    if pr is None:
        pr = OxmlElement("w:tcPr")
        el.insert(0, pr)
    s = OxmlElement("w:shd")
    s.set(qn("w:val"), "clear")
    s.set(qn("w:fill"), hexcolor)
    pr.append(s)


def borders(obj, **sides):
    """sides: top/bottom/left/right -> (sz_eighths_pt, hexcolor) or None."""
    is_cell = hasattr(obj, "_tc")
    el = obj._tc if is_cell else obj._p
    pr = el.find(qn("w:tcPr")) if is_cell else el.get_or_add_pPr()
    if pr is None:
        pr = OxmlElement("w:tcPr")
        el.insert(0, pr)
    tag = "w:tcBorders" if is_cell else "w:pBdr"
    bd = pr.find(qn(tag))
    if bd is None:
        bd = OxmlElement(tag)
        pr.append(bd)
    for side in ("top", "left", "bottom", "right"):
        if side not in sides:
            continue
        e = OxmlElement("w:" + side)
        spec = sides[side]
        if spec is None:
            e.set(qn("w:val"), "none")
        else:
            sz, col = spec
            e.set(qn("w:val"), "single")
            e.set(qn("w:sz"), str(sz))
            e.set(qn("w:space"), "2")
            e.set(qn("w:color"), col)
        bd.append(e)


def no_table_borders(tbl):
    pr = tbl._tbl.tblPr
    bd = OxmlElement("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement("w:" + side)
        e.set(qn("w:val"), "none")
        bd.append(e)
    pr.append(bd)


def cell_margins(tbl, top=36, bottom=36, left=90, right=90):
    pr = tbl._tbl.tblPr
    m = OxmlElement("w:tblCellMar")
    for side, v in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        e = OxmlElement("w:" + side)
        e.set(qn("w:w"), str(v))
        e.set(qn("w:type"), "dxa")
        m.append(e)
    pr.append(m)


def set_cols(section, num, space_tw=250):
    sectPr = section._sectPr
    cols = sectPr.find(qn("w:cols"))
    if cols is None:
        cols = OxmlElement("w:cols")
        sectPr.append(cols)
    cols.set(qn("w:num"), str(num))
    cols.set(qn("w:space"), str(space_tw))
    cols.set(qn("w:equalWidth"), "1")


def copy_page(dst, src):
    dst.page_width, dst.page_height = src.page_width, src.page_height
    for side in ("top", "bottom", "left", "right"):
        setattr(dst, side + "_margin", getattr(src, side + "_margin"))
    dst.footer_distance = src.footer_distance


def fix_widths(tbl, total_in, weights):
    tbl.autofit = False
    pr = tbl._tbl.tblPr
    lay = OxmlElement("w:tblLayout")
    lay.set(qn("w:type"), "fixed")
    pr.append(lay)
    tot = float(sum(weights))
    for i, wgt in enumerate(weights):
        w = Inches(total_in * wgt / tot)
        for row in tbl.rows:
            if i < len(row.cells):
                row.cells[i].width = w


def spacing(par, before=0, after=4, line=None):
    pf = par.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    if line:
        pf.line_spacing = line


def caps_run(par, text, size, color, font=UI, bold=True, space=None):
    r = par.add_run(text)
    r.font.name, r.font.size, r.font.bold = font, Pt(size), bold
    r.font.color.rgb = color
    if space:
        rpr = r._element.get_or_add_rPr()
        e = OxmlElement("w:spacing")
        e.set(qn("w:val"), str(space))
        rpr.append(e)
    return r


# ---------------------------------------------------------------- inline run -
def emit_inline(par, node, bold=False, italic=False, size=11.0,
                color=TEXT, font=SERIF):
    for k in node.kids:
        if isinstance(k, str):
            t = re.sub(r"\s+", " ", k)
            if not t.strip() and not par.runs:
                continue
            r = par.add_run(t)
            r.font.name, r.font.size = font, Pt(size)
            r.font.bold, r.font.italic = bold, italic
            r.font.color.rgb = color
        elif k.tag == "br":
            par.add_run().add_break()
        elif k.tag in ("b", "strong"):
            emit_inline(par, k, True, italic, size, color, font)
        elif k.tag in ("i", "em"):
            emit_inline(par, k, bold, True, size, color, font)
        elif k.tag == "cite":
            p2 = par
            r = p2.add_run("  " + k.text().strip())
            r.font.name, r.font.size, r.font.bold = UI, Pt(7.5), True
            r.font.color.rgb = MUTE
        elif k.tag == "span" and k.has("src"):
            par.add_run().add_break()
            r = par.add_run(k.text().strip())
            r.font.name, r.font.size, r.font.bold = UI, Pt(7.5), True
            r.font.color.rgb = BRASS
        elif k.tag == "span" and k.has("tag"):
            r = par.add_run(k.text().strip().upper() + "   ")
            r.font.name, r.font.size, r.font.bold = UI, Pt(7.5), True
            r.font.color.rgb = INK
        elif k.tag == "span" and k.has("small"):
            emit_inline(par, k, bold, italic, 8.2, GREY, font)
        elif k.tag in ("span", "div", "p", "a"):
            c = color
            if k.has("bad"):
                c = BLOOD
            elif k.has("ok"):
                c = INK
            emit_inline(par, k, bold, italic, size, c, font)
        else:
            emit_inline(par, k, bold, italic, size, color, font)


# ------------------------------------------------------------------ blocks --
class Writer(object):
    def __init__(self, doc):
        self.doc = doc
        self.base = doc.sections[0]
        self.page = 0
        self.metro = 0
        self.ncols = 1

    @property
    def width_in(self):
        """Usable text width, or 0 inside a table cell where Word decides."""
        if isinstance(self.doc, _CellDoc):
            return 0
        w = 8.5 - 0.9
        return w if self.ncols == 1 else (w - 0.35) / 2

    def columns(self, n):
        if isinstance(self.doc, _CellDoc) or n == self.ncols:
            return
        sec = self.doc.add_section(WD_SECTION.CONTINUOUS)
        copy_page(sec, self.base)
        set_cols(sec, n)
        self.ncols = n

    # -- simple paragraph kinds ---------------------------------------------
    SCALE = 0.80

    def para(self, node, size=11.0, color=TEXT, bold=False, italic=False,
             font=SERIF, before=0, after=3.2, line=1.1, align=None, indent=0):
        size *= self.SCALE
        p = self.doc.add_paragraph()
        spacing(p, before, after, line)
        if align is not None:
            p.alignment = align
        if indent:
            p.paragraph_format.left_indent = Pt(indent)
        emit_inline(p, node, bold, italic, size, color, font)
        return p

    def rule(self, weight=18, color=SH_INK, before=2, after=6):
        p = self.doc.add_paragraph()
        spacing(p, before, after)
        p.add_run().font.size = Pt(2)
        borders(p, bottom=(weight, color))
        return p

    def boxed(self, node, fill, border):
        t = self.doc.add_table(rows=1, cols=1)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        cell = t.cell(0, 0)
        cell.text = ""
        shade(cell, fill)
        for s in ("top", "bottom", "left", "right"):
            pass
        borders(cell, top=(8, border), bottom=(8, border),
                left=(8, border), right=(8, border))
        cell_margins(t, top=90, bottom=90, left=150, right=150)
        self._into(node, cell, first=True)
        self.doc.add_paragraph().paragraph_format.space_after = Pt(4)

    def _into(self, node, cell, first=False):
        """Render a container's children inside a table cell."""
        holder, self.doc = self.doc, _CellDoc(cell, first)
        try:
            for k in node.kids:
                self.block(k)
        finally:
            self.doc = holder

    # -- tables --------------------------------------------------------------
    def html_table(self, node, truth=False):
        rows = []
        for tr in self._rows(node):
            cells = [c for c in tr.kids if isinstance(c, Node) and c.tag in ("td", "th")]
            if cells:
                rows.append((tr, cells))
        if not rows:
            return
        ncol = max(len(c) for _, c in rows)
        t = self.doc.add_table(rows=len(rows), cols=ncol)
        no_table_borders(t)
        if self.width_in:
            if ncol == 2:
                wts = [62, 38]
            elif ncol >= 3:
                wts = [40] + [60.0 / (ncol - 1)] * (ncol - 1)
            else:
                wts = [100]
            fix_widths(t, self.width_in, wts)
        cell_margins(t, top=40, bottom=40, left=90, right=90)
        for ri, (tr, cells) in enumerate(rows):
            header = cells[0].tag == "th"
            tot = tr.has("tot")
            for ci in range(ncol):
                wc = t.cell(ri, ci)
                wc.text = ""
                p = wc.paragraphs[0]
                spacing(p, 1, 1, 1.12)
                if ci >= len(cells):
                    continue
                src = cells[ci]
                right = src.has("n")
                if right:
                    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
                if header:
                    shade(wc, SH_BRASS if src.has("g") else SH_INK)
                    emit_inline(p, src, True, False, 7.5,
                                RGBColor(0xFF, 0xFF, 0xFF), UI)
                    for r in p.runs:
                        r.text = r.text.upper()
                    continue
                if truth:
                    shade(wc, SH_LEFT if src.has("l") else SH_RIGHT)
                    emit_inline(p, src, False, False, 10.0,
                                BLOOD if src.has("l") else INK, SERIF)
                    for r in p.runs:
                        if not r.font.bold:
                            r.font.color.rgb = TEXT
                    continue
                if tot:
                    shade(wc, SH_TOT)
                    borders(wc, top=(8, SH_INK), bottom=(8, SH_INK))
                else:
                    borders(wc, bottom=(4, "D9D6CC"))
                col = BLOOD if (right and src.has("red")) else TEXT
                emit_inline(p, src, tot, False, 8.6 if right else 9.0,
                            col, NUM if right else SERIF)
        self.doc.add_paragraph().paragraph_format.space_after = Pt(3)

    def _rows(self, node):
        out = []
        for k in node.kids:
            if not isinstance(k, Node):
                continue
            if k.tag == "tr":
                out.append(k)
            elif k.tag in ("thead", "tbody"):
                out.extend(x for x in k.kids if isinstance(x, Node) and x.tag == "tr")
        return out

    def card_row(self, node, kind):
        """grid3 (three stacked cards) and stat (five figures) become tables."""
        cards = [k for k in node.kids if isinstance(k, Node) and k.tag == "div"]
        if not cards:
            return
        t = self.doc.add_table(rows=1, cols=len(cards))
        no_table_borders(t)
        cell_margins(t, top=50, bottom=50, left=80, right=80)
        for i, c in enumerate(cards):
            wc = t.cell(0, i)
            wc.text = ""
            holder, self.doc = self.doc, _CellDoc(wc, True)
            try:
                borders(wc, top=(18, "8C2F23" if kind == "grid3" else SH_INK))
                for k in c.kids:
                    if not isinstance(k, Node):
                        continue
                    if k.has("lbl"):
                        p = self.para(k, 7.0, MUTE, True, False, UI, 2, 1)
                        for r in p.runs:
                            r.text = r.text.upper()
                    elif k.has("big"):
                        self.para(k, 19.0, BLOOD, False, False, SERIF, 0, 1, 1.0)
                    elif k.has("v"):
                        self.para(k, 15.0, BLOOD if k.has("red") else INK,
                                  False, False, NUM, 0, 1, 1.0,
                                  WD_ALIGN_PARAGRAPH.CENTER)
                    elif k.has("k"):
                        p = self.para(k, 6.8, MUTE, False, False, UI, 1, 1, 1.1,
                                      WD_ALIGN_PARAGRAPH.CENTER)
                        for r in p.runs:
                            r.text = r.text.upper()
                    else:
                        self.para(k, 8.0, GREY, False, False, SERIF, 1, 1, 1.15)
            finally:
                self.doc = holder
        self.doc.add_paragraph().paragraph_format.space_after = Pt(3)

    def band_row(self, node):
        """trio / pay4 / phase: a row of top-ruled cells becomes a table row."""
        cells = [k for k in node.kids if isinstance(k, Node) and k.tag == "div"]
        if not cells:
            return
        t = self.doc.add_table(rows=1, cols=len(cells))
        no_table_borders(t)
        cell_margins(t, top=40, bottom=40, left=0, right=90)
        if self.width_in:
            fix_widths(t, self.width_in, [100.0 / len(cells)] * len(cells))
        for i, cd in enumerate(cells):
            wc = t.cell(0, i)
            wc.text = ""
            holder, self.doc = self.doc, _CellDoc(wc, True)
            try:
                borders(wc, top=(16, "8C2F23" if cd.has("bridge") else SH_INK))
                for k in cd.kids:
                    if not isinstance(k, Node):
                        continue
                    if k.has("ph") or k.has("mid"):
                        p = self.para(k, 6.8, BRASS, True, False, UI, 1, 2, 1.1)
                        for r in p.runs:
                            r.text = r.text.upper()
                    elif k.has("wh"):
                        self.para(k, 12.0, INK, False, False, SERIF, 0, 2, 1.05)
                    elif k.has("who"):
                        self.para(k, 8.3, INK, True, False, UI, 0, 1, 1.15)
                    elif k.has("t"):
                        self.para(k, 7.4, INK, True, False, UI, 0, 2, 1.18)
                    elif k.has("v"):
                        self.para(k, 11.4, BLOOD if k.has("bad") else INK,
                                  True, False, NUM, 0, 1, 1.0)
                    else:
                        self.para(k, 7.7, GREY, False, False, SERIF, 0, 1, 1.18)
            finally:
                self.doc = holder
        self.doc.add_paragraph().paragraph_format.space_after = Pt(3)

    # -- dispatch ------------------------------------------------------------
    def block(self, node):
        if isinstance(node, str):
            return
        t, c = node.tag, node
        if t == "div" and c.has("page"):
            self.page += 1
            if self.page > 1:
                self.columns(1)
                self.doc.add_page_break()
            for k in c.kids:
                self.block(k)
            return
        if t == "div" and c.has("foot"):
            return
        if t == "div" and c.has("kick"):
            par = self.doc.add_paragraph()
            spacing(par, 0, 8)
            caps_run(par, c.text().strip().upper(), 7.5, BRASS, space=56)
            return
        if t == "div" and c.has("bar"):
            self.rule(22, SH_INK, 2, 10)
            return
        if t == "div" and c.has("gap"):
            self.doc.add_paragraph().paragraph_format.space_after = Pt(6)
            return
        if t == "div" and c.has("ledger"):
            self.ledger(c)
            return
        if t == "div" and c.has("pay"):
            self.pay_row(c)
            return
        if t == "div" and c.has("quote"):
            kids = [k for k in c.kids if isinstance(k, Node)]
            body = next((k for k in kids if k.tag == "p"), None)
            src = next((k for k in kids if k.tag == "cite"), None)
            if body is not None:
                par = self.para(body, 14.0, INK, False, True, SERIF, 10, 3, 1.3)
                borders(par, top=(4, "D9D6CC"))
            if src is not None:
                par = self.doc.add_paragraph()
                spacing(par, 2, 5)
                caps_run(par, src.text().strip().upper(), 8.0, BRASS, space=32)
            return
        if t == "div" and c.has("close"):
            self.para(c, 10.8, TEXT, False, False, SERIF, 8, 4, 1.34)
            return
        if t == "div" and c.has("cols"):
            self.columns(2)
            self.flow(c)
            self.columns(1)
            return
        if t == "div" and c.has("elev"):
            self.metro += 1
            path = os.path.join(HERE, "img", "elev%02d.png" % self.metro)
            if os.path.exists(path):
                p = self.doc.add_paragraph()
                spacing(p, 4, 2)
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.add_run().add_picture(path, width=Inches(6.6))
            return
        if t == "h1":
            p = self.para(c, 21.0, INK, False, False, SERIF, 0, 3, 1.04)
            return
        if t == "h2":
            p = self.para(c, 13.0, INK, True, False, SERIF, 7, 3, 1.1)
            borders(p, bottom=(8, SH_INK))
            return
        if t == "h3":
            p = self.para(c, 9.6, INK, True, False, UI, 2, 2, 1.15)
            return
        if t in ("p", "div") and c.has("pull"):
            p = self.para(c, 11.5, INK, False, True, SERIF, 5, 5, 1.25,
                          indent=11)
            borders(p, left=(18, SH_BRASS))
            return
        if t == "div" and c.has("kicker"):
            p = self.doc.add_paragraph()
            spacing(p, 0, 6)
            caps_run(p, c.text().strip().upper(), 7.5, BRASS, space=44)
            return
        if t == "div" and c.has("sub"):
            self.para(c, 11.0, MUTE, False, True, SERIF, 0, 6, 1.24)
            return
        if t == "div" and c.has("rule"):
            self.rule()
            return
        if t == "div" and c.has("metro-hd"):
            kids = [k for k in c.kids if isinstance(k, Node)]
            name = next((k for k in kids if k.has("n")), None)
            rank = next((k for k in kids if k.has("r")), None)
            if name is not None:
                p = self.para(name, 20.0, INK, False, False, SERIF, 0, 1, 1.0)
            if rank is not None:
                p = self.doc.add_paragraph()
                spacing(p, 0, 5)
                caps_run(p, re.sub(r"\s+", " ", rank.text()).strip().upper(),
                         7.5, MUTE, space=24)
                borders(p, bottom=(14, SH_INK))
            return
        if t == "div" and c.has("box"):
            fill = SH_WARN if c.has("warn") else (SH_GOLD if c.has("gold") else SH_BOX)
            edge = "8C2F23" if c.has("warn") else (SH_BRASS if c.has("gold") else SH_INK)
            self.boxed(c, fill, edge)
            return
        if t == "div" and c.has("zbar"):
            tbl = self.doc.add_table(rows=1, cols=1)
            cell = tbl.cell(0, 0)
            cell.text = ""
            shade(cell, SH_GOLD)
            borders(cell, top=(8, SH_BRASS), bottom=(8, SH_BRASS),
                    left=(8, SH_BRASS), right=(8, SH_BRASS))
            cell_margins(tbl, top=70, bottom=70, left=140, right=140)
            kids = [k for k in c.kids if isinstance(k, Node)]
            lead = next((k for k in kids if k.tag == "b"), None)
            url = next((k for k in kids if k.has("u")), None)
            note = next((k for k in kids if k.has("small")), None)
            first = True
            for src, size, font, col, bold in (
                    (lead, 8.4, UI, INK, True),
                    (url, 7.6, NUM, INK, False),
                    (note, 8.2, SERIF, GREY, False)):
                if src is None:
                    continue
                par = cell.paragraphs[0] if first else cell.add_paragraph()
                first = False
                spacing(par, 0, 2, 1.18)
                r = par.add_run(re.sub(r"\s+", " ", src.text()).strip())
                r.font.name, r.font.size, r.font.bold = font, Pt(size), bold
                r.font.color.rgb = col
            self.doc.add_paragraph().paragraph_format.space_after = Pt(4)
            return
        if t == "div" and c.has("grid2"):
            halves = [k for k in c.kids if isinstance(k, Node) and k.tag == "div"]
            if len(halves) == 2:
                tb = self.doc.add_table(rows=1, cols=2)
                no_table_borders(tb)
                cell_margins(tb, top=0, bottom=0, left=0, right=110)
                if self.width_in:
                    fix_widths(tb, self.width_in, [50, 50])
                for i, half in enumerate(halves):
                    self._into(half, tb.cell(0, i), first=True)
                self.doc.add_paragraph().paragraph_format.space_after = Pt(3)
                return
            self.flow(c)
            return
        if t == "div" and c.has("grid3"):
            self.card_row(c, "grid3")
            return
        if t == "div" and (c.has("trio") or c.has("pay4") or c.has("phase")):
            self.band_row(c)
            return
        if t == "div" and c.has("rail"):
            p = self.doc.add_paragraph()
            spacing(p, 4, 4, 1.2)
            shade(p, SH_WARN)
            borders(p, left=(20, "8C2F23"))
            p.paragraph_format.left_indent = Pt(7)
            p.paragraph_format.right_indent = Pt(5)
            lead = next((k for k in c.kids
                         if isinstance(k, Node) and k.tag == "b" and k.has("h")), None)
            if lead is not None:
                caps_run(p, lead.text().strip().upper(), 7.4, BLOOD, space=22)
                rest, hit = Node("span"), False
                for k in c.kids:
                    if k is lead:
                        hit = True
                        continue
                    if hit:
                        rest.kids.append(k)
                emit_inline(p, rest, False, False, 9.2, TEXT, SERIF)
            else:
                emit_inline(p, c, False, False, 9.2, TEXT, SERIF)
            return
        if t == "div" and c.has("stat"):
            self.card_row(c, "stat")
            return
        if t == "div" and (c.has("q") or c.has("qt")):
            p = self.para(c, 9.2, GREY, False, c.has("qt"), SERIF, 3, 5, 1.26,
                          indent=10)
            borders(p, left=(12, SH_BRASS if c.has("qt") else "D9D6CC"))
            return
        if t == "div" and c.has("dn"):
            p = self.doc.add_paragraph()
            spacing(p, 7, 1)
            caps_run(p, c.text().strip().upper(), 7.5, BRASS, space=34)
            borders(p, top=(12, SH_INK))
            return
        if t == "div" and c.has("dq"):
            self.para(c, 12.5, BLOOD, False, True, SERIF, 1, 5, 1.2)
            return
        if t == "div" and c.has("seg"):
            self.para(c, 9.6, TEXT, False, False, SERIF, 0, 4, 1.3)
            return
        if t == "p" and c.has("d"):
            self.para(c, 10.5, BLOOD, True, False, SERIF, 5, 1, 1.18)
            return
        if t in ("p", "div") and c.has("small"):
            self.para(c, 8.2, GREY, False, False, SERIF, 0, 4, 1.2)
            return
        if t == "div" and c.has("traphd"):
            p = self.doc.add_paragraph()
            spacing(p, 4, 3)
            shade(p, SH_INK)
            caps_run(p, c.text().strip().upper(), 6.8,
                     RGBColor(0xFF, 0xFF, 0xFF), space=24)
            return
        if t == "div" and c.has("h"):
            self.para(c, 8.8, INK, True, False, UI, 3, 1, 1.15)
            return
        if t == "div" and c.has("m"):
            self.para(c, 8.2, GREY, False, False, NUM, 0, 1, 1.2)
            return
        if t == "table":
            self.html_table(c, truth=c.has("truth"))
            return
        if t in ("ol", "ul"):
            n = 0
            for k in c.kids:
                if isinstance(k, Node) and k.tag == "li":
                    n += 1
                    p = self.doc.add_paragraph()
                    spacing(p, 0, 3.4, 1.1)
                    p.paragraph_format.left_indent = Pt(20)
                    p.paragraph_format.first_line_indent = Pt(-20)
                    r = p.add_run(("%d. " % n) if t == "ol" else "\u2022  ")
                    r.font.name, r.font.size, r.font.bold = SERIF, Pt(10.5), True
                    r.font.color.rgb = INK
                    emit_inline(p, k, False, False, 10.4, TEXT, SERIF)
            self.doc.add_paragraph().paragraph_format.space_after = Pt(2)
            return
        if t == "p":
            self.para(c)
            return
        # plain container: inline content becomes its own paragraph
        if t in ("div", "body", "root", "html", "span"):
            self.flow(c)
            return

    def ledger(self, node):
        steps = [k for k in node.kids if isinstance(k, Node) and k.has("step")]
        if not steps:
            return
        t = self.doc.add_table(rows=len(steps), cols=2)
        no_table_borders(t)
        cell_margins(t, top=70, bottom=70, left=70, right=70)
        if self.width_in:
            fix_widths(t, self.width_in, [62, 38])
        for i, st in enumerate(steps):
            total = st.has("sum")
            kids = [k for k in st.kids if isinstance(k, Node)]
            label = next((k for k in kids if k.has("t")), None)
            value = next((k for k in kids if k.has("v")), None)
            lc, vc = t.cell(i, 0), t.cell(i, 1)
            for wc in (lc, vc):
                wc.text = ""
                if total:
                    shade(wc, SH_TOT)
                    borders(wc, top=(12, SH_INK), bottom=(12, SH_INK))
                else:
                    borders(wc, bottom=(4, "D9D6CC"))
            if label is not None:
                note = next((k for k in label.kids
                             if isinstance(k, Node) and k.tag == "i"), None)
                head = Node("p")
                head.kids = [k for k in label.kids if k is not note]
                par = lc.paragraphs[0]
                spacing(par, 1, 1, 1.18)
                emit_inline(par, head, total, False,
                            11.5 if total else 11.0, INK if total else TEXT, SERIF)
                if note is not None:
                    par2 = lc.add_paragraph()
                    spacing(par2, 0, 1, 1.15)
                    emit_inline(par2, note, total, False, 8.4, MUTE, SERIF)
            if value is not None:
                par = vc.paragraphs[0]
                spacing(par, 1, 1, 1.1)
                par.alignment = WD_ALIGN_PARAGRAPH.RIGHT
                col = BLOOD if value.has("neg") else INK
                emit_inline(par, value, total, False,
                            18.0 if total else 15.0, col, NUM)
        self.doc.add_paragraph().paragraph_format.space_after = Pt(5)

    def pay_row(self, node):
        cards = [k for k in node.kids if isinstance(k, Node)]
        if not cards:
            return
        t = self.doc.add_table(rows=1, cols=len(cards))
        no_table_borders(t)
        cell_margins(t, top=110, bottom=110, left=80, right=80)
        for i, card in enumerate(cards):
            wc = t.cell(0, i)
            wc.text = ""
            dark = card.has("free")
            edge = "8C2F23" if card.has("now") else SH_INK
            if dark:
                shade(wc, SH_INK)
            borders(wc, top=(8, edge), bottom=(8, edge),
                    left=(8, edge), right=(8, edge))
            first = True
            for k in card.kids:
                if not isinstance(k, Node):
                    continue
                par = wc.paragraphs[0] if first else wc.add_paragraph()
                first = False
                par.alignment = WD_ALIGN_PARAGRAPH.CENTER
                if k.has("k"):
                    spacing(par, 0, 4, 1.1)
                    caps_run(par, k.text().strip().upper(), 7.0,
                             RGBColor(0xC9, 0xD6, 0xCB) if dark else MUTE, space=28)
                elif k.has("n"):
                    spacing(par, 0, 3, 1.0)
                    col = (RGBColor(0xFF, 0xFF, 0xFF) if dark
                           else (BLOOD if card.has("now") else INK))
                    emit_inline(par, k, False, False, 19.0, col, SERIF)
                else:
                    spacing(par, 0, 0, 1.18)
                    emit_inline(par, k, False, False, 8.3,
                                RGBColor(0xC9, 0xD6, 0xCB) if dark else MUTE, SERIF)
        self.doc.add_paragraph().paragraph_format.space_after = Pt(4)

    INLINE = ("b", "strong", "i", "em", "cite", "a", "br")

    def flow(self, node):
        buf = Node("p")

        def flush():
            if any(k.strip() if isinstance(k, str) else True for k in buf.kids):
                self.para(buf)
            del buf.kids[:]

        for k in node.kids:
            if isinstance(k, str):
                if k.strip():
                    buf.kids.append(k)
                continue
            inline = k.tag in self.INLINE or (
                k.tag == "span" and not any(k.has(x) for x in ("u", "src")))
            if inline:
                buf.kids.append(k)
            else:
                flush()
                self.block(k)
        flush()


class _CellDoc(object):
    """Lets the writer emit paragraphs and tables inside a table cell."""

    def __init__(self, cell, reuse_first):
        self.cell = cell
        self._first = reuse_first

    def add_paragraph(self, *a, **kw):
        if self._first and self.cell.paragraphs:
            self._first = False
            return self.cell.paragraphs[0]
        return self.cell.add_paragraph(*a, **kw)

    def add_table(self, rows, cols):
        return self.cell.add_table(rows=rows, cols=cols)

    def add_page_break(self):
        pass


# ------------------------------------------------------------------- build --
def build(src="freedom-plan.html", dst="The-Exit-Plan.docx", footer=True):
    html = io.open(os.path.join(HERE, src), encoding="utf-8").read()
    b = Builder()
    b.feed(html)

    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Inches(8.5), Inches(11)
    for side in ("top", "bottom", "left", "right"):
        setattr(sec, side + "_margin", Inches(0.4))
    sec.footer_distance = Inches(0.3)

    st = doc.styles["Normal"]
    st.font.name, st.font.size, st.font.color.rgb = SERIF, Pt(9.3), TEXT
    st.paragraph_format.space_after = Pt(2.1)
    st.paragraph_format.line_spacing = 1.02

    fp = sec.footer.paragraphs[0] if footer else None
    if fp is None:
        pass
    else:
        _ = fp
    if fp is not None:
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = fp.add_run(FOOTER)
        r.font.name, r.font.size, r.font.bold = UI, Pt(7), False
        r.font.color.rgb = MUTE

    w = Writer(doc)
    w.block(b.root)

    out = os.path.join(HERE, dst)
    doc.save(out)
    print("wrote %s (%d bytes)" % (os.path.basename(out), os.path.getsize(out)))


if __name__ == "__main__":
    if len(sys.argv) > 2:
        build(sys.argv[1], sys.argv[2], footer=("--no-footer" not in sys.argv))
    else:
        build()
