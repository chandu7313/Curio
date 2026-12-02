import re
import os
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(f'''<w:tcMar {nsdecls("w")}>
        <w:top w:w="{top}" w:type="dxa"/>
        <w:bottom w:w="{bottom}" w:type="dxa"/>
        <w:left w:w="{left}" w:type="dxa"/>
        <w:right w:w="{right}" w:type="dxa"/>
    </w:tcMar>''')
    tcPr.append(tcMar)

def set_table_borders(table, color="D3D3D3"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(f'''<w:tblBorders {nsdecls("w")}>
        <w:top w:val="single" w:sz="4" w:space="0" w:color="{color}"/>
        <w:bottom w:val="single" w:sz="4" w:space="0" w:color="{color}"/>
        <w:left w:val="none"/>
        <w:right w:val="none"/>
        <w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color}"/>
        <w:insideV w:val="none"/>
    </w:tblBorders>''')
    tblPr.append(borders)

def format_inline_text(paragraph, text, base_font_size=11, is_code=False, is_bold=False):
    """Parses bold, italic, and inline code formatting."""
    # Pattern for **bold**, *italic*, `code`
    tokens = re.split(r'(\*\*.*?\*\*|\*.*?\*|`.*?`)', text)
    for token in tokens:
        if not token:
            continue
        if token.startswith('**') and token.endswith('**') and len(token) >= 4:
            run = paragraph.add_run(token[2:-2])
            run.bold = True
            run.font.name = 'Arial'
            run.font.size = Pt(base_font_size)
            run.font.color.rgb = RGBColor(30, 41, 59)
        elif token.startswith('*') and token.endswith('*') and len(token) >= 2 and not token.startswith('**'):
            run = paragraph.add_run(token[1:-1])
            run.italic = True
            run.font.name = 'Arial'
            run.font.size = Pt(base_font_size)
            run.font.color.rgb = RGBColor(71, 85, 105)
        elif token.startswith('`') and token.endswith('`') and len(token) >= 2:
            run = paragraph.add_run(token[1:-1])
            run.font.name = 'Consolas'
            run.font.size = Pt(base_font_size - 1)
            run.font.color.rgb = RGBColor(194, 65, 12)  # reddish-orange
        else:
            run = paragraph.add_run(token)
            run.bold = is_bold
            run.font.name = 'Consolas' if is_code else 'Arial'
            run.font.size = Pt(base_font_size)
            run.font.color.rgb = RGBColor(30, 41, 59)

def markdown_to_docx(md_path, docx_path, title="Curio Documentation"):
    with open(md_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    doc = Document()
    
    # Page setup - Margins
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)

    # Styles setup
    style_normal = doc.styles['Normal']
    style_normal.font.name = 'Arial'
    style_normal.font.size = Pt(11)
    style_normal.font.color.rgb = RGBColor(30, 41, 59)
    style_normal.paragraph_format.line_spacing = 1.15
    style_normal.paragraph_format.space_after = Pt(6)

    in_code_block = False
    code_block_lines = []
    in_table = False
    table_lines = []

    def flush_code_block():
        nonlocal in_code_block, code_block_lines
        if code_block_lines:
            tbl = doc.add_table(rows=1, cols=1)
            tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
            tbl.autofit = False
            cell = tbl.cell(0, 0)
            cell.width = Inches(6.5)
            set_cell_background(cell, "F8FAFC")
            set_cell_margins(cell, top=120, bottom=120, left=180, right=180)
            
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.05
            
            code_text = "".join(code_block_lines)
            run = p.add_run(code_text.rstrip())
            run.font.name = 'Consolas'
            run.font.size = Pt(9.5)
            run.font.color.rgb = RGBColor(15, 23, 42)
            
            # Empty spacing after table
            sp_p = doc.add_paragraph()
            sp_p.paragraph_format.space_after = Pt(6)
            code_block_lines = []
        in_code_block = False

    def flush_table():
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
            # Check if separator row
            if all(re.match(r'^:?-+:?$', c) for c in cols):
                continue
            parsed_rows.append(cols)

        if parsed_rows:
            max_cols = max(len(r) for r in parsed_rows)
            tbl = doc.add_table(rows=len(parsed_rows), cols=max_cols)
            tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
            set_table_borders(tbl, "CBD5E1")
            
            for row_idx, row_data in enumerate(parsed_rows):
                is_header = (row_idx == 0)
                for col_idx in range(max_cols):
                    cell = tbl.cell(row_idx, col_idx)
                    cell_text = row_data[col_idx] if col_idx < len(row_data) else ""
                    set_cell_margins(cell, top=100, bottom=100, left=120, right=120)
                    
                    if is_header:
                        set_cell_background(cell, "1E3A8A") # Navy Blue
                    elif row_idx % 2 == 1:
                        set_cell_background(cell, "F1F5F9") # Alternating light gray
                    else:
                        set_cell_background(cell, "FFFFFF")
                    
                    p = cell.paragraphs[0]
                    p.paragraph_format.space_before = Pt(2)
                    p.paragraph_format.space_after = Pt(2)
                    p.paragraph_format.line_spacing = 1.05
                    
                    if is_header:
                        run = p.add_run(cell_text)
                        run.bold = True
                        run.font.name = 'Arial'
                        run.font.size = Pt(10)
                        run.font.color.rgb = RGBColor(255, 255, 255)
                    else:
                        format_inline_text(p, cell_text, base_font_size=9.5)
            
            # Post table space
            sp_p = doc.add_paragraph()
            sp_p.paragraph_format.space_after = Pt(6)

        table_lines = []
        in_table = False

    for line in lines:
        stripped = line.strip()

        # Handle page breaks
        if stripped == r'\newpage':
            if in_code_block:
                flush_code_block()
            if in_table:
                flush_table()
            doc.add_page_break()
            continue

        # Handle Code Blocks
        if stripped.startswith('```'):
            if in_code_block:
                flush_code_block()
            else:
                if in_table:
                    flush_table()
                in_code_block = True
                code_block_lines = []
            continue

        if in_code_block:
            code_block_lines.append(line)
            continue

        # Handle Markdown Tables
        if stripped.startswith('|') and stripped.endswith('|'):
            in_table = True
            table_lines.append(line)
            continue
        elif in_table:
            flush_table()

        # Handle Headings
        if stripped.startswith('# '):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(18)
            p.paragraph_format.space_after = Pt(6)
            run = p.add_run(stripped[2:])
            run.bold = True
            run.font.name = 'Arial'
            run.font.size = Pt(20)
            run.font.color.rgb = RGBColor(15, 23, 42) # Slate 900
            continue
        elif stripped.startswith('## '):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(14)
            p.paragraph_format.space_after = Pt(4)
            run = p.add_run(stripped[3:])
            run.bold = True
            run.font.name = 'Arial'
            run.font.size = Pt(15)
            run.font.color.rgb = RGBColor(30, 58, 138) # Dark Blue
            continue
        elif stripped.startswith('### '):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(3)
            run = p.add_run(stripped[4:])
            run.bold = True
            run.font.name = 'Arial'
            run.font.size = Pt(12.5)
            run.font.color.rgb = RGBColor(51, 65, 85) # Slate 700
            continue
        elif stripped.startswith('#### '):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(2)
            run = p.add_run(stripped[5:])
            run.bold = True
            run.font.name = 'Arial'
            run.font.size = Pt(11)
            run.font.color.rgb = RGBColor(71, 85, 105)
            continue

        # Horizontal rule
        if stripped == '---':
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(8)
            run = p.add_run('—' * 55)
            run.font.color.rgb = RGBColor(203, 213, 225)
            continue

        # Blockquote
        if stripped.startswith('> '):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.4)
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after = Pt(3)
            format_inline_text(p, stripped[2:], base_font_size=10.5, is_bold=False)
            continue

        # Bullet List Items
        if re.match(r'^[-*]\s+', stripped):
            content = re.sub(r'^[-*]\s+', '', stripped)
            p = doc.add_paragraph(style='List Bullet')
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(2)
            format_inline_text(p, content, base_font_size=10.5)
            continue

        # Numbered List Items
        num_match = re.match(r'^\d+\.\s+', stripped)
        if num_match:
            content = stripped[len(num_match.group(0)):]
            p = doc.add_paragraph(style='List Number')
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(2)
            format_inline_text(p, content, base_font_size=10.5)
            continue

        # Empty lines
        if not stripped:
            continue

        # Normal Paragraph
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(4)
        format_inline_text(p, stripped, base_font_size=11)

    # Final cleanup if ended while parsing
    if in_code_block:
        flush_code_block()
    if in_table:
        flush_table()

    doc.save(docx_path)
    print(f"Successfully generated: {docx_path}")

if __name__ == '__main__':
    base_dir = "/Volumes/My Files/Projects/Curio"
    
    # 1. Project Report
    report_md = os.path.join(base_dir, "CURIO_DJANGO_PROJECT_REPORT.md")
    report_docx = os.path.join(base_dir, "CURIO_DJANGO_PROJECT_REPORT.docx")
    if os.path.exists(report_md):
        markdown_to_docx(report_md, report_docx, title="Curio Project Report")
        
    # 2. Technical Documentation
    docs_md = os.path.join(base_dir, "DJANGO_DOCUMENTATION.md")
    docs_docx = os.path.join(base_dir, "DJANGO_DOCUMENTATION.docx")
    if os.path.exists(docs_md):
        markdown_to_docx(docs_md, docs_docx, title="Curio Django Documentation")
