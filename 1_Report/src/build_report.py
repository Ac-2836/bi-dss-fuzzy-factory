"""Build 1_Report/FuzzyFactory_Report.docx from front.md + report.md.

Run:  python 1_Report/src/build_report.py
Then: powershell -File 1_Report/src/finalize_word.ps1   (updates contents/lists in Word, exports the PDF)
"""
import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from PIL import Image

SRC = Path(__file__).resolve().parent
OUT = SRC.parent / "FuzzyFactory_Report.docx"
TEXT_W = 16.0          # cm: A4 21 cm - left 3 cm - right 2 cm
MAX_IMG_H = 12.0       # cm
FONT = "Times New Roman"
MONO = "Consolas"
HEADER_TEXT = "Maven Fuzzy Factory – Business Intelligence and Decision Support System"

doc = Document()
state = {"chapter": 0, "fig": 0, "tab": 0, "top": True, "caption": None}


# ---------- low-level helpers ----------
def set_font(style_or_run, name=FONT, size=None, bold=None, italic=None, color=None):
    f = style_or_run.font
    f.name = name
    rpr = style_or_run.element.get_or_add_rPr()
    fonts = rpr.find(qn("w:rFonts"))
    if fonts is None:
        fonts = OxmlElement("w:rFonts")
        rpr.insert(0, fonts)
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        fonts.set(qn(a), name)
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        fonts.attrib.pop(qn(a), None)
    if size is not None:
        f.size = Pt(size)
    if bold is not None:
        f.bold = bold
    if italic is not None:
        f.italic = italic
    if color is not None:
        f.color.rgb = RGBColor.from_string(color)


PPR_AFTER_SHD = ("w:tabs", "w:suppressAutoHyphens", "w:kinsoku", "w:wordWrap", "w:overflowPunct",
                 "w:topLinePunct", "w:autoSpaceDE", "w:autoSpaceDN", "w:bidi", "w:adjustRightInd", "w:snapToGrid",
                 "w:spacing", "w:ind", "w:contextualSpacing", "w:mirrorIndents", "w:suppressOverlap", "w:jc",
                 "w:textDirection", "w:textAlignment", "w:textboxTightWrap", "w:outlineLvl", "w:divId", "w:cnfStyle",
                 "w:rPr", "w:sectPr", "w:pPrChange")
TCPR_AFTER_SHD = ("w:noWrap", "w:tcMar", "w:textDirection", "w:tcFitText", "w:vAlign", "w:hideMark")


def insert_ordered(parent, child, after_tags):
    for tag in after_tags:
        found = parent.find(qn(tag))
        if found is not None:
            found.addprevious(child)
            return
    parent.append(child)


def shade(el_pr, fill):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    after = TCPR_AFTER_SHD if el_pr.tag == qn("w:tcPr") else PPR_AFTER_SHD
    insert_ordered(el_pr, shd, after)


def add_field(par, instr, placeholder=""):
    def fc(t):
        e = OxmlElement("w:fldChar")
        e.set(qn("w:fldCharType"), t)
        r = OxmlElement("w:r")
        r.append(e)
        par._p.append(r)
    fc("begin")
    r = OxmlElement("w:r")
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = f" {instr} "
    r.append(it)
    par._p.append(r)
    fc("separate")
    if placeholder:
        par.add_run(placeholder)
    fc("end")


def keep_next(par, on=True):
    par.paragraph_format.keep_with_next = on


# ---------- styles ----------
def setup_styles():
    st = doc.styles
    normal = st["Normal"]
    set_font(normal, size=13)
    pf = normal.paragraph_format
    pf.line_spacing = 1.3
    pf.space_after = Pt(6)
    pf.space_before = Pt(0)
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    lang = OxmlElement("w:lang")
    lang.set(qn("w:val"), "en-US")
    insert_ordered(normal.element.get_or_add_rPr(), lang, ("w:eastAsianLayout", "w:specVanish", "w:oMath"))

    for name, size, before, after, align in (
        ("Heading 1", 16, 0, 18, WD_ALIGN_PARAGRAPH.CENTER),
        ("Heading 2", 14, 12, 6, WD_ALIGN_PARAGRAPH.LEFT),
        ("Heading 3", 13, 10, 4, WD_ALIGN_PARAGRAPH.LEFT),
    ):
        s = st[name]
        set_font(s, size=size, bold=True, italic=False, color="000000")
        s.paragraph_format.space_before = Pt(before)
        s.paragraph_format.space_after = Pt(after)
        s.paragraph_format.keep_with_next = True
        s.paragraph_format.alignment = align
        s.paragraph_format.line_spacing = 1.15

    def new(name, base="Normal"):
        s = st.add_style(name, 1)
        s.base_style = st[base]
        return s

    s = new("Front Heading")
    set_font(s, size=16, bold=True)
    s.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    s.paragraph_format.space_after = Pt(18)
    s.paragraph_format.keep_with_next = True

    for name in ("Figure Caption", "Table Caption"):
        s = new(name)
        set_font(s, size=11.5, italic=True)
        s.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        s.paragraph_format.line_spacing = 1.1
        s.paragraph_format.space_before = Pt(4)
        s.paragraph_format.space_after = Pt(10 if name == "Figure Caption" else 4)
    st["Table Caption"].paragraph_format.keep_with_next = True

    s = new("Code")
    set_font(s, name=MONO, size=8.5)
    s.paragraph_format.line_spacing = 1.0
    s.paragraph_format.space_after = Pt(0)
    s.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    s.paragraph_format.left_indent = Cm(0.2)
    shade(s.element.get_or_add_pPr(), "F2F2F2")

    s = new("Table Text")
    set_font(s, size=11)
    s.paragraph_format.line_spacing = 1.0
    s.paragraph_format.space_after = Pt(0)
    s.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT

    lb = st["List Bullet"]
    set_font(lb, size=13)
    lb.paragraph_format.space_after = Pt(3)
    lb.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY


# ---------- inline markdown ----------
TOKEN = re.compile(r"(\*\*.+?\*\*|`[^`]+`|\*[^*\s][^*]*?\*)")


def add_inline(par, text, bold=False, italic=False, size=None):
    for part in TOKEN.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            add_inline(par, part[2:-2], True, italic, size)
        elif part.startswith("`") and part.endswith("`") and len(part) > 2:
            r = par.add_run(part[1:-1])
            set_font(r, name=MONO, size=(size or 13) - 2, bold=bold, italic=italic)
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            add_inline(par, part[1:-1], bold, True, size)
        else:
            r = par.add_run(part)
            r.bold = bold or None
            r.italic = italic or None
            if size:
                r.font.size = Pt(size)


def para(text, style=None, align=None):
    p = doc.add_paragraph(style=style)
    add_inline(p, text)
    if align is not None:
        p.alignment = align
    state["top"] = False
    return p


# ---------- block elements ----------
def heading(text):
    front = text.endswith("{front}")
    text = text.replace("{front}", "").replace("`", "").strip()
    if front:
        p = doc.add_paragraph(text, style="Front Heading")
    else:
        p = doc.add_paragraph(text, style="Heading 1")
        if text.startswith("CHAPTER"):
            state["chapter"] += 1
            state["fig"] = state["tab"] = 0
    p.paragraph_format.page_break_before = not state["top"]
    state["top"] = False


def number_cell(t):
    return re.fullmatch(r"[−\-+]?[\d,.]+ ?%?|[\d,.]+ / [\d,.]+|—", t.strip()) is not None


def table(rows, caption_opts):
    caption, opts = caption_opts
    small = "small" in opts
    size = 9.5 if small else 11
    if caption and "nolist" not in opts:
        state["tab"] += 1
        cp = doc.add_paragraph(f"Table {state['chapter']}.{state['tab']}. {caption}", style="Table Caption")
        keep_next(cp)
    ncol = len(rows[0])
    # column widths from content
    weights = []
    for j in range(ncol):
        col = [re.sub(r"[*`]", "", r[j]) if j < len(r) else "" for r in rows]
        longest_word = max((len(w) for c in col for w in c.split()), default=4)
        avg = sum(len(c) for c in col) / len(col)
        weights.append(max(avg, longest_word * 1.25, 4))
    char_cm = 0.235 * size / 11
    mins = []
    for j in range(ncol):
        words = [w for r in rows for w in re.sub(r"[*`]", "", r[j] if j < len(r) else "").split()]
        mins.append(min(max((len(w) for w in words), default=3) * char_cm + 0.5, 5.5))
    if sum(mins) > TEXT_W:
        mins = [m * TEXT_W / sum(mins) for m in mins]
    # columns whose share would be below their minimum get the minimum; the rest share what is left
    fixed = set()
    while True:
        free = [j for j in range(ncol) if j not in fixed]
        rest = TEXT_W - sum(mins[j] for j in fixed)
        fw = sum(weights[j] for j in free) or 1
        widths = [mins[j] if j in fixed else rest * weights[j] / fw for j in range(ncol)]
        short = [j for j in free if widths[j] < mins[j]]
        if not short:
            break
        fixed.update(short)

    t = doc.add_table(rows=len(rows), cols=ncol)
    t.style = doc.styles["Table Grid"]
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    tblPr = t._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    insert_ordered(tblPr, layout, ("w:tblCellMar", "w:tblLook", "w:tblCaption", "w:tblDescription"))
    for j, w in enumerate(widths):
        t.columns[j].width = Cm(w)
    for i, r in enumerate(rows):
        row = t.rows[i]
        trPr = row._tr.get_or_add_trPr()
        cs = OxmlElement("w:cantSplit")
        trPr.append(cs)
        if i == 0:
            h = OxmlElement("w:tblHeader")
            trPr.append(h)
        for j in range(ncol):
            cell = row.cells[j]
            cell.width = Cm(widths[j])
            txt = r[j] if j < len(r) else ""
            p = cell.paragraphs[0]
            p.style = doc.styles["Table Text"]
            if i == 0:
                add_inline(p, txt, bold=True, size=size)
                shade(cell._tc.get_or_add_tcPr(), "D9E2F3")
            else:
                add_inline(p, txt, size=size)
                if j > 0 and number_cell(txt):
                    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            if i < len(rows) - 1 and len(rows) <= 25:
                keep_next(p)
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(2)
    sp.paragraph_format.line_spacing = 0.8
    state["top"] = False


def image(path, caption, opts):
    full = (SRC / path).resolve()
    px_w, px_h = Image.open(full).size
    w = float(opts.get("w", min(TEXT_W, px_w / 96 * 2.54)))
    if w * px_h / px_w > MAX_IMG_H:
        w = MAX_IMG_H * px_w / px_h
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(0)
    keep_next(p)
    p.add_run().add_picture(str(full), width=Cm(w))
    state["fig"] += 1
    caption = caption.strip()
    if not caption.endswith("."):
        caption += "."
    cp = doc.add_paragraph(style="Figure Caption")
    add_inline(cp, f"Figure {state['chapter']}.{state['fig']}. {caption}")
    state["top"] = False


def code_block(lines):
    lines = [l.rstrip() for l in lines]
    while lines and not lines[-1]:
        lines.pop()
    for i, l in enumerate(lines):
        p = doc.add_paragraph(style="Code")
        p.add_run(l if l else " ")
        if i < len(lines) - 1:
            keep_next(p)
        else:
            p.paragraph_format.space_after = Pt(8)
    state["top"] = False


def numbered(n, text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.9)
    p.paragraph_format.first_line_indent = Cm(-0.6)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.tab_stops.add_tab_stop(Cm(0.9))
    add_inline(p, f"{n}.\t{text}")
    state["top"] = False


# ---------- sections ----------
def footer_page_number(section, header=False):
    section.footer.is_linked_to_previous = False
    fp = section.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_field(fp, "PAGE", "1")
    section.header.is_linked_to_previous = False
    hp = section.header.paragraphs[0]
    if header:
        hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        r = hp.add_run(HEADER_TEXT)
        set_font(r, size=10, italic=True, color="595959")
        pPr = hp._p.get_or_add_pPr()
        bdr = OxmlElement("w:pBdr")
        b = OxmlElement("w:bottom")
        for k, v in (("w:val", "single"), ("w:sz", "4"), ("w:space", "1"), ("w:color", "808080")):
            b.set(qn(k), v)
        bdr.append(b)
        insert_ordered(pPr, bdr, ("w:shd",) + PPR_AFTER_SHD)


def page_numbering(section, fmt):
    pg = OxmlElement("w:pgNumType")
    pg.set(qn("w:fmt"), fmt)
    pg.set(qn("w:start"), "1")
    insert_ordered(section._sectPr, pg, ("w:cols", "w:formProt", "w:vAlign", "w:noEndnote", "w:titlePg",
                                         "w:textDirection", "w:bidi", "w:rtlGutter", "w:docGrid", "w:printerSettings"))


def new_section(fmt, header):
    s = doc.add_section(WD_SECTION.NEW_PAGE)
    old = s._sectPr.find(qn("w:pgBorders"))
    if old is not None:
        s._sectPr.remove(old)
    page_numbering(s, fmt)
    footer_page_number(s, header)
    state["top"] = True


def page_setup(section):
    section.page_width, section.page_height = Cm(21), Cm(29.7)
    section.left_margin, section.right_margin = Cm(3), Cm(2)
    section.top_margin, section.bottom_margin = Cm(2), Cm(2)
    section.header_distance = section.footer_distance = Cm(1)


def cover():
    s = doc.sections[0]
    borders = OxmlElement("w:pgBorders")
    borders.set(qn("w:offsetFrom"), "page")
    for side in ("top", "left", "bottom", "right"):
        b = OxmlElement(f"w:{side}")
        for k, v in (("w:val", "thinThickSmallGap"), ("w:sz", "18"), ("w:space", "24"), ("w:color", "1F3864")):
            b.set(qn(k), v)
        borders.append(b)
    insert_ordered(s._sectPr, borders, ("w:lnNumType", "w:pgNumType", "w:cols", "w:formProt", "w:vAlign",
                                         "w:noEndnote", "w:titlePg", "w:textDirection", "w:bidi", "w:rtlGutter",
                                         "w:docGrid", "w:printerSettings"))

    def line(text, size, bold=False, before=0, after=0, italic=False):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(before)
        p.paragraph_format.space_after = Pt(after)
        p.paragraph_format.line_spacing = 1.15
        r = p.add_run(text)
        set_font(r, size=size, bold=bold, italic=italic)
        return p

    line("VIETNAM NATIONAL UNIVERSITY HO CHI MINH CITY", 13, True)
    line("UNIVERSITY OF INFORMATION TECHNOLOGY", 13, True)
    line("FACULTY OF INFORMATION SYSTEMS", 13, True, after=12)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(SRC.parent / "images" / "C0_uit_logo.png"), width=Cm(4))
    line("FINAL PROJECT REPORT", 15, True, before=30, after=8)
    line("MAVEN FUZZY FACTORY:", 22, True, after=4)
    line("A BUSINESS INTELLIGENCE AND DECISION", 16, True)
    line("SUPPORT SYSTEM FOR AN ONLINE TOY STORE", 16, True, after=36)
    line("Course: MSIS4263.R12.CTTT – Business Intelligence and Decision Support Systems", 13)
    line("Lecturers: Nguyễn Thị Kim Phụng – Đỗ Ngọc Phúc", 13, after=24)

    t = doc.add_table(rows=3, cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    data = (("Students", "Student ID"), ("Phạm Minh Quân", "24521448"), ("Nguyễn Trần Khải Hưng", "24520614"))
    for i, (a, b) in enumerate(data):
        for j, v in enumerate((a, b)):
            c = t.rows[i].cells[j]
            c.width = Cm(6 if j == 0 else 3.5)
            pp = c.paragraphs[0]
            pp.alignment = WD_ALIGN_PARAGRAPH.LEFT if j == 0 else WD_ALIGN_PARAGRAPH.CENTER
            r = pp.add_run(v)
            set_font(r, size=13, bold=(i == 0))
    line("Ho Chi Minh City, December 2026", 13, True, before=120)
    new_section("lowerRoman", header=False)


# ---------- driver ----------
def build(lines):
    i = 0
    while i < len(lines):
        l = lines[i].rstrip("\n")
        s = l.strip()
        i += 1
        if not s:
            continue
        if s == "::cover":
            cover()
        elif s in ("::toc", "::lof", "::lot"):
            title, instr = {
                "::toc": ("CONTENTS", 'TOC \\o "1-2" \\h \\z \\u'),
                "::lof": ("LIST OF FIGURES", 'TOC \\h \\z \\t "Figure Caption,1"'),
                "::lot": ("LIST OF TABLES", 'TOC \\h \\z \\t "Table Caption,1"'),
            }[s]
            heading(title + " {front}")
            p = doc.add_paragraph()
            add_field(p, instr, "Update this field in Word.")
        elif s == "::body":
            new_section("decimal", header=True)
        elif s.startswith("::right "):
            para(s[8:], align=WD_ALIGN_PARAGRAPH.RIGHT)
        elif s.startswith("::mdx "):
            path = (SRC / s[6:].strip()).resolve()
            code_block(path.read_text(encoding="utf-8-sig").splitlines())
        elif s.startswith("# "):
            heading(s[2:])
        elif s.startswith("## "):
            doc.add_paragraph(s[3:].replace("`", ""), style="Heading 2")
            state["top"] = False
        elif s.startswith("### "):
            doc.add_paragraph(s[4:].replace("`", ""), style="Heading 3")
            state["top"] = False
        elif s.startswith("Table: "):
            m = re.match(r"Table: (.*?)\s*(\{(.*)\})?$", s)
            state["caption"] = (m.group(1), m.group(3) or "")
        elif s.startswith("|"):
            rows = []
            i -= 1
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-+:?", c) for c in cells if c):
                    rows.append(cells)
                elif not any(cells):
                    pass
                i += 1
            cap = state["caption"] or (None, "")
            state["caption"] = None
            table(rows, cap)
        elif s.startswith("!["):
            m = re.match(r"!\[(.*?)\]\((.*?)\)(\{(.*)\})?$", s)
            alt, path, opts = m.group(1), m.group(2), {}
            for kv in (m.group(4) or "").split():
                k, v = kv.split("=")
                opts[k] = v
            j = i
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j < len(lines) and re.match(r"^\*Figure \d+\.\d+\.", lines[j].strip()):
                alt = re.sub(r"^\*Figure \d+\.\d+\.\s*", "", lines[j].strip()).rstrip("*")
                i = j + 1
            image(path, alt, opts)
        elif s.startswith("```"):
            block = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                block.append(lines[i])
                i += 1
            i += 1
            code_block(block)
        elif s.startswith("- "):
            p = doc.add_paragraph(style="List Bullet")
            add_inline(p, s[2:])
            state["top"] = False
        elif re.match(r"^\d+\. ", s):
            n, text = s.split(". ", 1)
            numbered(n, text)
        elif s.startswith(">"):
            continue
        else:
            para(s)


setup_styles()
page_setup(doc.sections[0])
text = (SRC / "front.md").read_text(encoding="utf-8") + "\n" + (SRC / "report.md").read_text(encoding="utf-8")
build(text.splitlines())
for sec in doc.sections:
    page_setup(sec)
doc.save(OUT)
print("saved", OUT, "chapters:", state["chapter"])
