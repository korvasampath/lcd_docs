#!/usr/bin/env python3
"""
gen_mad.py — LCD Controller IP Micro-Architecture Document Generator
Output  : lcd_controller_mad.docx
Version : Step 1 — Skeleton: styles, page layout, cover page, TOC, headers/footers
"""

import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# ============================================================
# PATHS
# ============================================================
OUTPUT_FILE = "lcd_controller_mad.docx"
IMAGES_DIR  = "images"

# ============================================================
# COLORS (ARM / Synopsys datasheet palette)
# ============================================================
CLR_NAVY    = RGBColor(0x1F, 0x4E, 0x79)   # Heading 1
CLR_BLUE    = RGBColor(0x2E, 0x75, 0xB6)   # Heading 2
CLR_DKGRAY  = RGBColor(0x40, 0x40, 0x40)   # Heading 3
CLR_BODY    = RGBColor(0x1A, 0x1A, 0x1A)   # Body text
CLR_WHITE   = RGBColor(0xFF, 0xFF, 0xFF)   # Table header text
CLR_ALTROW  = RGBColor(0xD9, 0xD9, 0xD9)   # Alternating table row
CLR_NOTEBG  = RGBColor(0xFF, 0xF2, 0xCC)   # NOTE box background
CLR_CAPTION = RGBColor(0x60, 0x60, 0x60)   # Figure/table captions
CLR_COVER_LINE = RGBColor(0x1F, 0x4E, 0x79)  # Cover page accent line

# Hex strings for XML (no '#')
HEX_TBLHDR  = "000000"   # Table header background (black)
HEX_ALTROW  = "D9D9D9"
HEX_NOTEBG  = "FFF2CC"
HEX_COVER_BG= "1F4E79"   # Cover title band
HEX_LTGRAY  = "E8E8E8"   # Placeholder image box

# ============================================================
# DOCUMENT CONSTANTS
# ============================================================
DOC_TITLE    = "Micro-Architecture Document"
DOC_SUBTITLE = "LCD Controller IP"
DOC_VERSION  = "Rev 1.0"
DOC_DATE     = "2026-04-28"
DOC_STATUS   = "Final"
DOC_COMPANY  = "[COMPANY NAME]"
DOC_CONFID   = "Confidential"
DOC_COPYRIGHT= f"© {DOC_COMPANY} 2026. All Rights Reserved."

# ============================================================
# XML HELPERS
# ============================================================

def _set_cell_shading(cell, fill_hex):
    """Apply solid background colour to a table cell."""
    tc   = cell._tc
    tcPr = tc.get_or_add_tcPr()
    # Remove any existing shading
    for existing in tcPr.findall(qn('w:shd')):
        tcPr.remove(existing)
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'),   'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'),  fill_hex)
    tcPr.append(shd)


def _set_cell_borders(cell, color_hex="AAAAAA", sz="4"):
    """Apply thin border to all four sides of a cell."""
    tc   = cell._tc
    tcPr = tc.get_or_add_tcPr()
    for existing in tcPr.findall(qn('w:tcBorders')):
        tcPr.remove(existing)
    tcBdr = OxmlElement('w:tcBorders')
    for side in ('top', 'left', 'bottom', 'right'):
        el = OxmlElement(f'w:{side}')
        el.set(qn('w:val'),   'single')
        el.set(qn('w:sz'),    sz)
        el.set(qn('w:space'), '0')
        el.set(qn('w:color'), color_hex)
        tcBdr.append(el)
    tcPr.append(tcBdr)


def _set_para_spacing(para, before=0, after=60, line=None):
    """Set paragraph spacing (before/after in twips, line in twips)."""
    pPr  = para._p.get_or_add_pPr()
    for existing in pPr.findall(qn('w:spacing')):
        pPr.remove(existing)
    sp = OxmlElement('w:spacing')
    sp.set(qn('w:before'), str(before))
    sp.set(qn('w:after'),  str(after))
    if line:
        sp.set(qn('w:line'),     str(line))
        sp.set(qn('w:lineRule'), 'auto')
    pPr.append(sp)


def _add_bottom_border_to_para(para, color_hex, sz="8"):
    """Draw a bottom border line under a paragraph (used for H1 rule)."""
    pPr = para._p.get_or_add_pPr()
    for existing in pPr.findall(qn('w:pBdr')):
        pPr.remove(existing)
    pBdr   = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'),   'single')
    bottom.set(qn('w:sz'),    sz)
    bottom.set(qn('w:space'), '1')
    bottom.set(qn('w:color'), color_hex)
    pBdr.append(bottom)
    pPr.append(pBdr)


def _insert_field(run, field_code):
    """Insert a Word field (e.g. PAGE, NUMPAGES) into a run."""
    fldChar1 = OxmlElement('w:fldChar')
    fldChar1.set(qn('w:fldCharType'), 'begin')
    run._r.append(fldChar1)

    instr = OxmlElement('w:instrText')
    instr.set(qn('xml:space'), 'preserve')
    instr.text = field_code
    run._r.append(instr)

    fldChar2 = OxmlElement('w:fldChar')
    fldChar2.set(qn('w:fldCharType'), 'end')
    run._r.append(fldChar2)


def _disable_autospace(para):
    """Disable auto-spacing between Asian and Latin text (cosmetic)."""
    pPr = para._p.get_or_add_pPr()
    for tag in ('w:autoSpaceDE', 'w:autoSpaceDN'):
        el = OxmlElement(tag)
        el.set(qn('w:val'), '0')
        pPr.append(el)


# ============================================================
# DOCUMENT SETUP
# ============================================================

def _setup_styles(doc):
    """Modify built-in styles for professional semiconductor datasheet look."""
    styles = doc.styles

    # --- Normal (body text) ---
    normal = styles['Normal']
    normal.font.name       = 'Calibri'
    normal.font.size       = Pt(10)
    normal.font.color.rgb  = CLR_BODY

    # --- Heading 1 ---
    h1 = styles['Heading 1']
    h1.font.name      = 'Calibri'
    h1.font.size      = Pt(16)
    h1.font.bold      = True
    h1.font.color.rgb = CLR_NAVY
    h1.font.italic    = False
    h1.paragraph_format.space_before = Pt(18)
    h1.paragraph_format.space_after  = Pt(4)

    # --- Heading 2 ---
    h2 = styles['Heading 2']
    h2.font.name      = 'Calibri'
    h2.font.size      = Pt(13)
    h2.font.bold      = True
    h2.font.color.rgb = CLR_BLUE
    h2.font.italic    = False
    h2.paragraph_format.space_before = Pt(12)
    h2.paragraph_format.space_after  = Pt(3)

    # --- Heading 3 ---
    h3 = styles['Heading 3']
    h3.font.name      = 'Calibri'
    h3.font.size      = Pt(11)
    h3.font.bold      = True
    h3.font.color.rgb = CLR_DKGRAY
    h3.font.italic    = False
    h3.paragraph_format.space_before = Pt(8)
    h3.paragraph_format.space_after  = Pt(2)

    # --- List Bullet ---
    try:
        lb = styles['List Bullet']
        lb.font.name      = 'Calibri'
        lb.font.size      = Pt(10)
        lb.font.color.rgb = CLR_BODY
    except KeyError:
        pass


def _set_page_layout(doc):
    """A4 page, 2.5 cm margins on all sides."""
    section = doc.sections[0]
    section.page_width    = Cm(21.0)
    section.page_height   = Cm(29.7)
    section.left_margin   = Cm(2.5)
    section.right_margin  = Cm(2.5)
    section.top_margin    = Cm(2.5)
    section.bottom_margin = Cm(2.5)


def _setup_headers_footers(doc):
    """
    Header  : [COMPANY NAME] (left) | LCD Controller IP — MAD (right)
    Footer  : Rev 1.0 | 2026-04-28 (left) | CONFIDENTIAL (centre) | Page X of Y (right)
    A thin separator line is placed on the header via a bottom border.
    """
    section = doc.sections[0]

    # ---- HEADER ----
    header = section.header
    header.is_linked_to_previous = False

    # Clear default content
    for para in header.paragraphs:
        for run in para.runs:
            run.text = ''

    # Use a 1-row, 2-col table for left / right alignment
    hdr_tbl = header.add_table(rows=1, cols=2, width=Cm(16.0))
    hdr_tbl.style = 'Table Grid'
    # Remove all visible borders from the header table
    for row in hdr_tbl.rows:
        for cell in row.cells:
            _clear_cell_borders(cell)

    # Left cell — company name
    l_cell = hdr_tbl.cell(0, 0)
    l_para = l_cell.paragraphs[0]
    l_para.alignment = WD_ALIGN_PARAGRAPH.LEFT
    lr = l_para.add_run(DOC_COMPANY)
    lr.font.name      = 'Calibri'
    lr.font.size      = Pt(9)
    lr.font.bold      = True
    lr.font.color.rgb = CLR_NAVY

    # Right cell — document title
    r_cell = hdr_tbl.cell(0, 1)
    r_para = r_cell.paragraphs[0]
    r_para.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    rr = r_para.add_run('LCD Controller IP — Micro-Architecture Document')
    rr.font.name      = 'Calibri'
    rr.font.size      = Pt(9)
    rr.font.color.rgb = CLR_DKGRAY

    # Bottom border on last header paragraph (separator line)
    sep_para = header.add_paragraph()
    _set_para_spacing(sep_para, before=0, after=0)
    _add_bottom_border_to_para(sep_para, "1F4E79", sz="12")

    # ---- FOOTER ----
    footer = section.footer
    footer.is_linked_to_previous = False

    for para in footer.paragraphs:
        for run in para.runs:
            run.text = ''

    ftr_tbl = footer.add_table(rows=1, cols=3, width=Cm(16.0))
    ftr_tbl.style = 'Table Grid'
    for row in ftr_tbl.rows:
        for cell in row.cells:
            _clear_cell_borders(cell)

    # Left — version / date
    fl = ftr_tbl.cell(0, 0).paragraphs[0]
    fl.alignment = WD_ALIGN_PARAGRAPH.LEFT
    flr = fl.add_run(f'{DOC_VERSION} │ {DOC_DATE}')
    flr.font.name      = 'Calibri'
    flr.font.size      = Pt(8)
    flr.font.color.rgb = CLR_DKGRAY

    # Centre — confidential
    fc = ftr_tbl.cell(0, 1).paragraphs[0]
    fc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fcr = fc.add_run(DOC_CONFID.upper())
    fcr.font.name      = 'Calibri'
    fcr.font.size      = Pt(8)
    fcr.font.bold      = True
    fcr.font.color.rgb = CLR_NAVY

    # Right — page X of Y
    fr = ftr_tbl.cell(0, 2).paragraphs[0]
    fr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    fr.add_run('Page ').font.size = Pt(8)
    pg_run = fr.add_run()
    pg_run.font.size = Pt(8)
    _insert_field(pg_run, 'PAGE')
    fr.add_run(' of ').font.size = Pt(8)
    tot_run = fr.add_run()
    tot_run.font.size = Pt(8)
    _insert_field(tot_run, 'NUMPAGES')


def _clear_cell_borders(cell):
    """Remove all visible borders from a cell (used in header/footer tables)."""
    tc   = cell._tc
    tcPr = tc.get_or_add_tcPr()
    for existing in tcPr.findall(qn('w:tcBorders')):
        tcPr.remove(existing)
    tcBdr = OxmlElement('w:tcBorders')
    for side in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        el = OxmlElement(f'w:{side}')
        el.set(qn('w:val'),   'none')
        el.set(qn('w:sz'),    '0')
        el.set(qn('w:space'), '0')
        el.set(qn('w:color'), 'auto')
        tcBdr.append(el)
    tcPr.append(tcBdr)


# ============================================================
# CONTENT HELPERS  (reused throughout all sections)
# ============================================================

def add_h1(doc, number, title):
    """Numbered Heading 1 with bottom border rule."""
    para = doc.add_heading(f'{number}. {title}', level=1)
    _add_bottom_border_to_para(para, "1F4E79", sz="8")
    _set_para_spacing(para, before=240, after=80)
    return para


def add_h2(doc, number, title):
    """Numbered Heading 2."""
    para = doc.add_heading(f'{number} {title}', level=2)
    _set_para_spacing(para, before=160, after=40)
    return para


def add_h3(doc, number, title):
    """Numbered Heading 3."""
    para = doc.add_heading(f'{number} {title}', level=3)
    _set_para_spacing(para, before=100, after=20)
    return para


def add_body(doc, text):
    """Standard body paragraph."""
    para = doc.add_paragraph(text)
    para.style = doc.styles['Normal']
    _set_para_spacing(para, before=0, after=60)
    return para


def add_bullet(doc, text, level=0):
    """Bullet list item."""
    para = doc.add_paragraph(style='List Bullet')
    run = para.add_run(text)
    run.font.name      = 'Calibri'
    run.font.size      = Pt(10)
    run.font.color.rgb = CLR_BODY
    _set_para_spacing(para, before=0, after=20)
    return para


def add_note(doc, text):
    """Yellow NOTE box."""
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.LEFT
    cell = tbl.cell(0, 0)
    _set_cell_shading(cell, HEX_NOTEBG)
    _set_cell_borders(cell, color_hex="D4A000", sz="4")
    para = cell.paragraphs[0]
    para.style = doc.styles['Normal']
    bold_run = para.add_run("NOTE:  ")
    bold_run.bold            = True
    bold_run.font.name       = 'Calibri'
    bold_run.font.size       = Pt(10)
    body_run = para.add_run(text)
    body_run.font.name       = 'Calibri'
    body_run.font.size       = Pt(10)
    body_run.font.color.rgb  = CLR_BODY
    doc.add_paragraph()    # vertical space after box
    return tbl


def add_table(doc, headers, rows, col_widths=None, caption=None):
    """
    Professional table with black header row and alternating grey rows.
    headers  : list of column header strings
    rows     : list of tuples / lists (one per data row)
    col_widths : list of Cm() widths (optional)
    caption  : string shown below the table (optional)
    """
    ncols = len(headers)
    tbl   = doc.add_table(rows=1 + len(rows), cols=ncols)
    tbl.style = 'Table Grid'
    tbl.alignment = WD_TABLE_ALIGNMENT.LEFT

    # Optional column widths
    if col_widths:
        for i, w in enumerate(col_widths):
            for row in tbl.rows:
                row.cells[i].width = w

    # Header row
    hdr_row = tbl.rows[0]
    for i, hdr in enumerate(headers):
        cell = hdr_row.cells[i]
        _set_cell_shading(cell, HEX_TBLHDR)
        _set_cell_borders(cell, color_hex="FFFFFF", sz="4")
        para = cell.paragraphs[0]
        para.alignment = WD_ALIGN_PARAGRAPH.LEFT
        run = para.add_run(hdr)
        run.font.name      = 'Calibri'
        run.font.size      = Pt(9)
        run.font.bold      = True
        run.font.color.rgb = CLR_WHITE

    # Data rows
    for r_idx, row_data in enumerate(rows):
        tbl_row = tbl.rows[r_idx + 1]
        fill    = HEX_ALTROW if r_idx % 2 == 0 else "FFFFFF"
        for c_idx, cell_text in enumerate(row_data):
            cell = tbl_row.cells[c_idx]
            _set_cell_shading(cell, fill)
            _set_cell_borders(cell, color_hex="AAAAAA", sz="4")
            para = cell.paragraphs[0]
            para.alignment = WD_ALIGN_PARAGRAPH.LEFT
            run = para.add_run(str(cell_text))
            run.font.name      = 'Calibri'
            run.font.size      = Pt(9)
            run.font.color.rgb = CLR_BODY

    # Caption below table
    if caption:
        cap_para = doc.add_paragraph()
        cap_para.alignment = WD_ALIGN_PARAGRAPH.LEFT
        cap_run = cap_para.add_run(caption)
        cap_run.font.name      = 'Calibri'
        cap_run.font.size      = Pt(9)
        cap_run.font.italic    = True
        cap_run.font.color.rgb = CLR_CAPTION
        _set_para_spacing(cap_para, before=20, after=80)

    doc.add_paragraph()   # space after table
    return tbl


def add_image_slot(doc, filename, caption, width_cm=14.0):
    """
    Insert an image if the file exists in images/.
    Otherwise draw a light-grey placeholder box.
    Caption is placed below the image, centred and italic.
    """
    img_path = os.path.join(IMAGES_DIR, filename)

    if os.path.exists(img_path):
        para = doc.add_paragraph()
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = para.add_run()
        run.add_picture(img_path, width=Cm(width_cm))
    else:
        # Placeholder box
        tbl = doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        cell = tbl.cell(0, 0)
        _set_cell_shading(cell, HEX_LTGRAY)
        _set_cell_borders(cell, color_hex="AAAAAA", sz="6")
        cell.width = Cm(width_cm)
        # Force a fixed height via XML
        tr  = cell._tc.getparent()
        trPr = tr.get_or_add_trPr()
        trH  = OxmlElement('w:trHeight')
        trH.set(qn('w:val'),  '1800')   # ~3.2 cm
        trH.set(qn('w:hRule'), 'exact')
        trPr.append(trH)

        para = cell.paragraphs[0]
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = para.add_run(f'\n[ {filename} ]\nSave PNG to images/ folder')
        run.font.name      = 'Calibri'
        run.font.size      = Pt(10)
        run.font.italic    = True
        run.font.color.rgb = RGBColor(0x80, 0x80, 0x80)
        doc.add_paragraph()

    # Caption
    cap_para = doc.add_paragraph()
    cap_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap_run = cap_para.add_run(caption)
    cap_run.font.name      = 'Calibri'
    cap_run.font.size      = Pt(9)
    cap_run.font.italic    = True
    cap_run.font.color.rgb = CLR_CAPTION
    _set_para_spacing(cap_para, before=20, after=120)


def add_code_block(doc, text):
    """Monospaced code / register-field block."""
    para = doc.add_paragraph()
    para.style = doc.styles['Normal']
    run = para.add_run(text)
    run.font.name      = 'Courier New'
    run.font.size      = Pt(9)
    run.font.color.rgb = CLR_DKGRAY
    _set_para_spacing(para, before=20, after=40)
    return para


def add_spacer(doc, lines=1):
    """Empty paragraph for vertical breathing room."""
    for _ in range(lines):
        para = doc.add_paragraph()
        _set_para_spacing(para, before=0, after=0)


# ============================================================
# COVER PAGE
# ============================================================

def build_cover_page(doc):
    """
    Professional semiconductor IP cover page:
      - Top band in navy with IP title
      - Document type, version, date, classification
      - Company placeholder box top-right
      - Copyright footer line
    """
    # ---- Top decorative band (1-row table, navy background) ----
    band_tbl = doc.add_table(rows=1, cols=2)
    band_tbl.alignment = WD_TABLE_ALIGNMENT.LEFT

    # Left: IP title
    l_cell = band_tbl.cell(0, 0)
    _set_cell_shading(l_cell, HEX_COVER_BG)
    _clear_cell_borders(l_cell)
    l_cell.width = Cm(12)
    # Row height
    tr   = l_cell._tc.getparent()
    trPr = tr.get_or_add_trPr()
    trH  = OxmlElement('w:trHeight')
    trH.set(qn('w:val'),  '1400')
    trH.set(qn('w:hRule'), 'exact')
    trPr.append(trH)

    lp = l_cell.paragraphs[0]
    lp.alignment = WD_ALIGN_PARAGRAPH.LEFT
    lr = lp.add_run('  LCD Controller IP')
    lr.font.name      = 'Calibri'
    lr.font.size      = Pt(22)
    lr.font.bold      = True
    lr.font.color.rgb = CLR_WHITE

    # Right: company placeholder
    r_cell = band_tbl.cell(0, 1)
    _set_cell_shading(r_cell, HEX_COVER_BG)
    _clear_cell_borders(r_cell)
    r_cell.width = Cm(4)
    rp = r_cell.paragraphs[0]
    rp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    rr = rp.add_run(f'{DOC_COMPANY}  ')
    rr.font.name      = 'Calibri'
    rr.font.size      = Pt(11)
    rr.font.bold      = True
    rr.font.color.rgb = CLR_WHITE

    add_spacer(doc, 2)

    # ---- Subtitle ----
    sub_para = doc.add_paragraph()
    sub_para.alignment = WD_ALIGN_PARAGRAPH.LEFT
    sub_run = sub_para.add_run(DOC_TITLE)
    sub_run.font.name      = 'Calibri'
    sub_run.font.size      = Pt(28)
    sub_run.font.bold      = True
    sub_run.font.color.rgb = CLR_NAVY
    _set_para_spacing(sub_para, before=0, after=80)

    # Accent line under subtitle
    acc_para = doc.add_paragraph()
    _add_bottom_border_to_para(acc_para, "1F4E79", sz="16")
    _set_para_spacing(acc_para, before=0, after=160)

    add_spacer(doc, 2)

    # ---- Metadata table ----
    meta = [
        ('Document Number',  'LCD-CTRL-MAD-001'),
        ('Version',          DOC_VERSION),
        ('Date',             DOC_DATE),
        ('Status',           DOC_STATUS),
        ('Classification',   DOC_CONFID),
        ('Target Device',    'GC9306X — QVGA 240×320 RGB565'),
        ('Technology',       'Technology Independent (parameterised)'),
        ('Prepared by',      DOC_COMPANY + ' RTL Engineering'),
    ]
    meta_tbl = doc.add_table(rows=len(meta), cols=2)
    meta_tbl.alignment = WD_TABLE_ALIGNMENT.LEFT

    for i, (label, value) in enumerate(meta):
        l_cell = meta_tbl.cell(i, 0)
        r_cell = meta_tbl.cell(i, 1)
        _set_cell_shading(l_cell, "D9D9D9")
        _set_cell_shading(r_cell, "FFFFFF")
        _set_cell_borders(l_cell)
        _set_cell_borders(r_cell)
        l_cell.width = Cm(4.5)
        r_cell.width = Cm(11.5)

        lp = l_cell.paragraphs[0]
        lr = lp.add_run(label)
        lr.font.name      = 'Calibri'
        lr.font.size      = Pt(10)
        lr.font.bold      = True
        lr.font.color.rgb = CLR_BODY

        rp = r_cell.paragraphs[0]
        rr = rp.add_run(value)
        rr.font.name      = 'Calibri'
        rr.font.size      = Pt(10)
        rr.font.color.rgb = CLR_BODY

    add_spacer(doc, 4)

    # ---- Copyright footer on cover ----
    copy_para = doc.add_paragraph()
    copy_para.alignment = WD_ALIGN_PARAGRAPH.LEFT
    _add_bottom_border_to_para(copy_para, "1F4E79", sz="8")
    _set_para_spacing(copy_para, before=0, after=40)

    copy_txt = doc.add_paragraph()
    copy_txt.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cr = copy_txt.add_run(DOC_COPYRIGHT + '  |  ' + DOC_CONFID)
    cr.font.name      = 'Calibri'
    cr.font.size      = Pt(9)
    cr.font.italic    = True
    cr.font.color.rgb = CLR_DKGRAY

    doc.add_page_break()


# ============================================================
# TABLE OF CONTENTS
# ============================================================

def build_toc(doc):
    """
    Insert a TOC heading and a Word TOC field.
    User must right-click → 'Update Field' (or press F9) in Word/LibreOffice
    to populate page numbers.
    """
    toc_heading = doc.add_paragraph('Table of Contents')
    toc_heading.style = doc.styles['Heading 1']
    toc_heading.runs[0].font.color.rgb = CLR_NAVY
    _add_bottom_border_to_para(toc_heading, "1F4E79", sz="8")
    _set_para_spacing(toc_heading, before=0, after=120)

    # TOC field — picks up Heading 1–3 styles automatically
    para = doc.add_paragraph()
    _set_para_spacing(para, before=0, after=0)
    run = para.add_run()

    fld_begin = OxmlElement('w:fldChar')
    fld_begin.set(qn('w:fldCharType'), 'begin')
    run._r.append(fld_begin)

    instr = OxmlElement('w:instrText')
    instr.set(qn('xml:space'), 'preserve')
    instr.text = r'TOC \o "1-3" \h \z \u'
    run._r.append(instr)

    fld_sep = OxmlElement('w:fldChar')
    fld_sep.set(qn('w:fldCharType'), 'separate')
    run._r.append(fld_sep)

    placeholder = doc.add_paragraph()
    ph_run = placeholder.add_run(
        'Right-click here → Update Field to generate page numbers.'
    )
    ph_run.font.name      = 'Calibri'
    ph_run.font.size      = Pt(10)
    ph_run.font.italic    = True
    ph_run.font.color.rgb = RGBColor(0x80, 0x80, 0x80)

    fld_end = OxmlElement('w:fldChar')
    fld_end.set(qn('w:fldCharType'), 'end')
    run._r.append(fld_end)

    doc.add_page_break()


# ============================================================
# SECTION STUBS  (filled in subsequent steps)
# ============================================================

def build_section_stub(doc, number, title):
    """Temporary placeholder used until a section is fully implemented."""
    add_h1(doc, number, title)
    note_para = doc.add_paragraph()
    note_para.style = doc.styles['Normal']
    run = note_para.add_run(f'[Section {number} — content to be added in a subsequent step.]')
    run.font.italic    = True
    run.font.color.rgb = RGBColor(0xAA, 0xAA, 0xAA)
    doc.add_page_break()


# ============================================================
# MAIN
# ============================================================

def main():
    doc = Document()

    # 1. Global page layout
    _set_page_layout(doc)

    # 2. Styles
    _setup_styles(doc)

    # 3. Headers / footers
    _setup_headers_footers(doc)

    # 4. Cover page
    build_cover_page(doc)

    # 5. Table of Contents
    build_toc(doc)

    # 6–27. Section stubs (replaced step-by-step)
    SECTIONS = [
        (1,  'Introduction'),
        (2,  'Features'),
        (3,  'Configuration Parameters'),
        (4,  'Architecture Overview'),
        (5,  'Functional Modes of Operation'),
        (6,  'Pin Interface Description'),
        (7,  'Sub-Block Descriptions'),
        (8,  'CDC Architecture'),
        (9,  'Reset Architecture'),
        (10, 'Initialization Sequence'),
        (11, 'Transaction Flows'),
        (12, 'SPI Timing Specification'),
        (13, 'Register Reference'),
        (14, 'Pixel Format Reference'),
        (15, 'Memory Bandwidth and Performance'),
        (16, 'Design and Integration Constraints'),
        (17, 'Technology-Dependent Elements'),
        (18, 'Debug and Diagnostics'),
        (19, 'Interrupt Service Routine (ISR) Guide'),
        (20, 'Known Limitations and TBD Items'),
        (21, 'Glossary and Acronyms'),
        (22, 'Revision History'),
    ]

    for num, title in SECTIONS:
        build_section_stub(doc, num, title)

    # Save
    doc.save(OUTPUT_FILE)
    print(f'Generated: {OUTPUT_FILE}')
    print('Open in Word/LibreOffice, then right-click the TOC and select "Update Field".')


if __name__ == '__main__':
    main()
