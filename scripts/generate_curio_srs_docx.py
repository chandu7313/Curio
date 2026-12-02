import re
import os
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=140, right=140):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(f'''<w:tcMar {nsdecls("w")}>
        <w:top w:w="{top}" w:type="dxa"/>
        <w:bottom w:w="{bottom}" w:type="dxa"/>
        <w:left w:w="{left}" w:type="dxa"/>
        <w:right w:w="{right}" w:type="dxa"/>
    </w:tcMar>''')
    tcPr.append(tcMar)

def set_table_borders(table, color="B0B0B0"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(f'''<w:tblBorders {nsdecls("w")}>
        <w:top w:val="single" w:sz="4" w:space="0" w:color="{color}"/>
        <w:bottom w:val="single" w:sz="4" w:space="0" w:color="{color}"/>
        <w:left w:val="single" w:sz="4" w:space="0" w:color="{color}"/>
        <w:right w:val="single" w:sz="4" w:space="0" w:color="{color}"/>
        <w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color}"/>
        <w:insideV w:val="single" w:sz="4" w:space="0" w:color="{color}"/>
    </w:tblBorders>''')
    tblPr.append(borders)

def add_header_footer(doc):
    for s_idx, section in enumerate(doc.sections):
        # Configure Header
        header = section.header
        p_hdr = header.paragraphs[0]
        p_hdr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p_hdr.paragraph_format.space_after = Pt(0)
        p_hdr.paragraph_format.space_before = Pt(0)
        r_hdr = p_hdr.add_run("CURIO | SOFTWARE REQUIREMENTS SPECIFICATION")
        r_hdr.font.name = "Arial"
        r_hdr.font.size = Pt(8.5)
        r_hdr.font.bold = True
        r_hdr.font.color.rgb = RGBColor(50, 50, 50)

        # Configure Footer
        footer = section.footer
        p_ftr = footer.paragraphs[0]
        p_ftr.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_ftr.paragraph_format.space_after = Pt(0)
        p_ftr.paragraph_format.space_before = Pt(0)
        
        # Add "Curio •Report "
        r_ftr = p_ftr.add_run("Curio •Report ")
        r_ftr.font.name = "Arial"
        r_ftr.font.size = Pt(9)
        r_ftr.font.color.rgb = RGBColor(60, 60, 60)
        
        # Add Dynamic Page Number field
        fldSimple = OxmlElement('w:fldSimple')
        fldSimple.set(qn('w:instr'), 'PAGE')
        p_ftr._p.append(fldSimple)

def format_inline_text(paragraph, text, base_font_size=10, is_code=False, is_bold=False):
    tokens = re.split(r'(\*\*.*?\*\*|\*.*?\*|`.*?`)', text)
    for token in tokens:
        if not token:
            continue
        if token.startswith('**') and token.endswith('**') and len(token) >= 4:
            run = paragraph.add_run(token[2:-2])
            run.bold = True
            run.font.name = 'Arial'
            run.font.size = Pt(base_font_size)
            run.font.color.rgb = RGBColor(20, 20, 20)
        elif token.startswith('*') and token.endswith('*') and len(token) >= 2 and not token.startswith('**'):
            run = paragraph.add_run(token[1:-1])
            run.italic = True
            run.font.name = 'Arial'
            run.font.size = Pt(base_font_size)
            run.font.color.rgb = RGBColor(60, 60, 60)
        elif token.startswith('`') and token.endswith('`') and len(token) >= 2:
            run = paragraph.add_run(token[1:-1])
            run.font.name = 'Consolas'
            run.font.size = Pt(base_font_size - 0.5)
            run.font.color.rgb = RGBColor(180, 50, 20)
        else:
            run = paragraph.add_run(token)
            run.bold = is_bold
            run.font.name = 'Consolas' if is_code else 'Arial'
            run.font.size = Pt(base_font_size)
            run.font.color.rgb = RGBColor(20, 20, 20)

def generate_curio_srs():
    md_path = "/Volumes/My Files/Projects/Curio/CURIO_SRS_REPORT.md"
    docx_path = "/Volumes/My Files/Projects/Curio/CURIO_SRS_REPORT.docx"
    
    with open(md_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    doc = Document()
    
    # 1 inch margins all around
    for section in doc.sections:
        section.top_margin = Inches(0.8)
        section.bottom_margin = Inches(0.8)
        section.left_margin = Inches(0.9)
        section.right_margin = Inches(0.9)

    add_header_footer(doc)

    # Base Styles
    style_normal = doc.styles['Normal']
    style_normal.font.name = 'Arial'
    style_normal.font.size = Pt(10)
    style_normal.font.color.rgb = RGBColor(20, 20, 20)
    style_normal.paragraph_format.line_spacing = 1.15
    style_normal.paragraph_format.space_after = Pt(4)

    in_code_block = False
    code_block_lines = []
    in_table = False
    table_lines = []

    def flush_code():
        nonlocal in_code_block, code_block_lines
        if code_block_lines:
            tbl = doc.add_table(rows=1, cols=1)
            tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
            tbl.autofit = False
            cell = tbl.cell(0, 0)
            cell.width = Inches(6.7)
            set_cell_background(cell, "F3F4F6")
            set_cell_margins(cell, top=100, bottom=100, left=150, right=150)
            set_table_borders(tbl, "D1D5DB")
            
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.05
            
            run = p.add_run("".join(code_block_lines).rstrip())
            run.font.name = 'Consolas'
            run.font.size = Pt(8.5)
            run.font.color.rgb = RGBColor(17, 24, 39)
            
            sp_p = doc.add_paragraph()
            sp_p.paragraph_format.space_after = Pt(4)
            code_block_lines = []
        in_code_block = False

    def flush_tbl():
        nonlocal in_table, table_lines
        if not table_lines:
            in_table = False
            return
        
        parsed_rows = []
        for line in table_lines:
            clean = line.strip().strip('|')
            if not clean:
                continue
            cols = [c.strip() for c in clean.split('|')]
            if all(re.match(r'^:?-+:?$', c) for c in cols):
                continue
            parsed_rows.append(cols)

        if parsed_rows:
            max_cols = max(len(r) for r in parsed_rows)
            tbl = doc.add_table(rows=len(parsed_rows), cols=max_cols)
            tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
            set_table_borders(tbl, "9CA3AF")
            
            for row_idx, row_data in enumerate(parsed_rows):
                is_header = (row_idx == 0)
                for col_idx in range(max_cols):
                    cell = tbl.cell(row_idx, col_idx)
                    cell_text = row_data[col_idx] if col_idx < len(row_data) else ""
                    set_cell_margins(cell, top=80, bottom=80, left=100, right=100)
                    
                    if is_header:
                        set_cell_background(cell, "E5E7EB") # Light grey header like the PDF
                    else:
                        set_cell_background(cell, "FFFFFF")
                    
                    p = cell.paragraphs[0]
                    p.paragraph_format.space_before = Pt(2)
                    p.paragraph_format.space_after = Pt(2)
                    p.paragraph_format.line_spacing = 1.1
                    
                    if is_header:
                        run = p.add_run(cell_text)
                        run.bold = True
                        run.font.name = 'Arial'
                        run.font.size = Pt(9.5)
                        run.font.color.rgb = RGBColor(17, 24, 39)
                    else:
                        format_inline_text(p, cell_text, base_font_size=9)
            
            sp_p = doc.add_paragraph()
            sp_p.paragraph_format.space_after = Pt(4)

        table_lines = []
        in_table = False

    first_h1_skipped = False

    for line in lines:
        stripped = line.strip()

        # Page breaks
        if stripped == r'\newpage':
            if in_code_block:
                flush_code()
            if in_table:
                flush_tbl()
            doc.add_page_break()
            continue

        # Skip document title header line if repeated
        if stripped == '# CURIO | SOFTWARE REQUIREMENTS SPECIFICATION':
            continue

        # Code block boundaries
        if stripped.startswith('```'):
            if in_code_block:
                flush_code()
            else:
                if in_table:
                    flush_tbl()
                in_code_block = True
                code_block_lines = []
            continue

        if in_code_block:
            code_block_lines.append(line)
            continue

        # Table rows
        if stripped.startswith('|') and stripped.endswith('|'):
            in_table = True
            table_lines.append(line)
            continue
        elif in_table:
            flush_tbl()

        # Cover page Title handling
        if stripped == '# CURIO':
            # Large Title like CAMPUS CONNECT
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(70)
            p.paragraph_format.space_after = Pt(6)
            run = p.add_run("CURIO")
            run.bold = True
            run.font.name = 'Arial'
            run.font.size = Pt(24)
            run.font.color.rgb = RGBColor(17, 24, 39)
            continue

        if stripped.startswith('### Universal In-Situ AI Learning'):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(40)
            run = p.add_run("Universal In-Situ AI Learning Assistant & Knowledge Graph Engine")
            run.font.name = 'Arial'
            run.font.size = Pt(13)
            run.font.color.rgb = RGBColor(55, 65, 81)
            continue

        if stripped.startswith('## LOVELY PROFESSIONAL UNIVERSITY'):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(2)
            run = p.add_run("LOVELY PROFESSIONAL UNIVERSITY")
            run.bold = True
            run.font.name = 'Arial'
            run.font.size = Pt(16)
            run.font.color.rgb = RGBColor(194, 65, 12)
            continue

        if stripped == '*Transforming Education Transforming India*':
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(40)
            run = p.add_run("Transforming Education Transforming India")
            run.italic = True
            run.font.name = 'Arial'
            run.font.size = Pt(11)
            run.font.color.rgb = RGBColor(75, 85, 99)
            continue

        if stripped == '### Software Requirements Specification':
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(8)
            run = p.add_run("Software Requirements Specification")
            run.bold = True
            run.font.name = 'Arial'
            run.font.size = Pt(16)
            run.font.color.rgb = RGBColor(17, 24, 39)
            continue

        if stripped.startswith('**COURSE CODE: INT253**'):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(30)
            run = p.add_run("COURSE CODE: INT253")
            run.bold = True
            run.font.name = 'Arial'
            run.font.size = Pt(12)
            run.font.color.rgb = RGBColor(17, 24, 39)
            continue

        if stripped == '**Prepared for**':
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(50)
            p.paragraph_format.space_after = Pt(2)
            run = p.add_run("Prepared for")
            run.font.name = 'Arial'
            run.font.size = Pt(11)
            continue

        if stripped == '**Continuous Assessment 3**':
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(10)
            run = p.add_run("Continuous Assessment 3")
            run.bold = True
            run.font.name = 'Arial'
            run.font.size = Pt(12)
            continue

        # Headings
        if stripped.startswith('## '):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(14)
            p.paragraph_format.space_after = Pt(4)
            run = p.add_run(stripped[3:])
            run.bold = True
            run.font.name = 'Arial'
            run.font.size = Pt(13)
            run.font.color.rgb = RGBColor(17, 24, 39)
            continue

        if stripped.startswith('### '):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(3)
            run = p.add_run(stripped[4:])
            run.bold = True
            run.font.name = 'Arial'
            run.font.size = Pt(11)
            run.font.color.rgb = RGBColor(31, 41, 55)
            continue

        if stripped.startswith('#### '):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(2)
            run = p.add_run(stripped[5:])
            run.bold = True
            run.font.name = 'Arial'
            run.font.size = Pt(10)
            run.font.color.rgb = RGBColor(55, 65, 81)
            continue

        # Horizontal Rule
        if stripped == '---':
            continue

        # Blockquote
        if stripped.startswith('> '):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.3)
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            format_inline_text(p, stripped[2:], base_font_size=9.5)
            continue

        # Bullet List Items
        if re.match(r'^[-*•]\s+', stripped):
            content = re.sub(r'^[-*•]\s+', '', stripped)
            p = doc.add_paragraph(style='List Bullet')
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(2)
            format_inline_text(p, content, base_font_size=9.5)
            continue

        # Numbered List Items
        num_match = re.match(r'^\d+\.\s+', stripped)
        if num_match:
            content = stripped[len(num_match.group(0)):]
            p = doc.add_paragraph(style='List Number')
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(2)
            format_inline_text(p, content, base_font_size=9.5)
            continue

        if not stripped:
            continue

        # Normal Paragraph
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(4)
        format_inline_text(p, stripped, base_font_size=10)

    if in_code_block:
        flush_code()
    if in_table:
        flush_tbl()

    doc.save(docx_path)
    print(f"Successfully generated: {docx_path}")

if __name__ == '__main__':
    generate_curio_srs()
