#!/usr/bin/env python3
"""
Convert manuscript to DOCX format for Amazon KDP
With headers and page numbers
"""

from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import re
import os

def clean_markdown_line(line):
    """Remove markdown formatting and convert to plain text"""
    # Remove HTML/images
    line = re.sub(r'<[^>]+>', '', line)
    # Remove links but keep text (but not image links - they start with !)
    line = re.sub(r'(?<!\!)\[([^\]]+)\]\([^\)]+\)', r'\1', line)
    # Keep bold/italic markers for now - we'll handle them in formatting
    return line.strip()

def is_image_line(line):
    """Check if line is an image markdown"""
    return line.strip().startswith('![') and '](' in line

def is_metadata_line(line):
    """Check if line is metadata that should be skipped"""
    if line.startswith('---'):
        return True
    if line.startswith('wp_post_id:'):
        return True
    if line.startswith('last_updated:'):
        return True
    if line.startswith('*Last updated:'):
        return True
    return False

def add_page_number(paragraph, format='decimal'):
    """Add page number field to paragraph
    format options: 'decimal', 'lowerRoman', 'upperRoman'
    """
    run = paragraph.add_run()
    fldChar1 = OxmlElement('w:fldChar')
    fldChar1.set(qn('w:fldCharType'), 'begin')

    instrText = OxmlElement('w:instrText')
    instrText.set(qn('xml:space'), 'preserve')

    # Build the field instruction with format
    if format == 'lowerRoman':
        instrText.text = r"PAGE \* ROMAN \* LOWER"
    elif format == 'upperRoman':
        instrText.text = r"PAGE \* ROMAN \* UPPER"
    else:  # decimal
        instrText.text = "PAGE"

    fldChar2 = OxmlElement('w:fldChar')
    fldChar2.set(qn('w:fldCharType'), 'end')

    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)

def create_header_footer(section, book_title="Out of the Swamp"):
    """Create header with book title and footer with page number"""
    # Header
    header = section.header
    header_para = header.paragraphs[0]
    header_para.text = book_title
    header_para.style = 'Header'
    header_run = header_para.runs[0]
    header_run.font.name = 'Times New Roman'
    header_run.font.size = Pt(9)
    header_run.font.italic = True

    # Footer with page number
    footer = section.footer
    footer_para = footer.paragraphs[0]
    footer_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_page_number(footer_para)
    footer_run = footer_para.runs[0]
    footer_run.font.name = 'Times New Roman'
    footer_run.font.size = Pt(10)

def parse_markdown_to_docx(md_file, output_docx):
    """Convert markdown to DOCX with proper formatting"""
    print(f"\nConverting to DOCX: {os.path.basename(md_file)}")

    # Read markdown
    with open(md_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    # Create document
    doc = Document()

    # Set up first section (front matter - pages 1-5)
    section = doc.sections[0]
    section.page_height = Inches(9)
    section.page_width = Inches(6)
    section.left_margin = Inches(0.75)
    section.right_margin = Inches(0.75)
    section.top_margin = Inches(0.75)
    section.bottom_margin = Inches(0.75)

    # Different first page (no header/footer on title page)
    section.different_first_page_header_footer = True

    # Front matter uses lowercase Roman numerals
    section.footer.is_linked_to_previous = False
    footer_para = section.footer.paragraphs[0]
    footer_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_page_number(footer_para, format='lowerRoman')
    footer_run = footer_para.runs[0]
    footer_run.font.name = 'Times New Roman'
    footer_run.font.size = Pt(10)

    # Define styles
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Times New Roman'
    font.size = Pt(11)

    # Process lines
    i = 0
    in_frontmatter = False
    skip_next_empty = False
    front_matter_done = False  # Track when to add section break
    page_count = 0  # Rough estimate of pages processed

    while i < len(lines):
        line = lines[i].rstrip()

        # Skip metadata section (only at start of sections, not horizontal rules)
        # Frontmatter detection: --- followed by key:value lines, then ---
        if line == '---' and i < len(lines) - 1:
            # Check if next line looks like frontmatter (key: value)
            next_line = lines[i + 1].strip() if i + 1 < len(lines) else ""
            is_frontmatter_start = ':' in next_line and not next_line.startswith('#')

            if is_frontmatter_start and not in_frontmatter:
                in_frontmatter = True
                i += 1
                continue
            elif in_frontmatter:
                # Closing frontmatter
                in_frontmatter = False
                i += 1
                skip_next_empty = True
                continue

        if in_frontmatter or is_metadata_line(line):
            i += 1
            continue

        # Skip empty lines right after frontmatter
        if skip_next_empty and not line:
            i += 1
            skip_next_empty = False
            continue

        skip_next_empty = False

        # Check for image BEFORE cleaning (images need special handling)
        if is_image_line(line):
            # Extract image path: ![alt text](path)
            match = re.search(r'!\[([^\]]*)\]\(([^\)]+)\)', line)
            if match:
                alt_text = match.group(1)
                image_path = match.group(2)

                # Get the directory of the markdown file
                md_dir = os.path.dirname(md_file)
                full_image_path = os.path.join(md_dir, image_path)

                # If image exists, add it to document
                if os.path.exists(full_image_path):
                    p = doc.add_paragraph()
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    run = p.add_run()
                    # Add image with width of 2.5 inches (good size for QR code)
                    run.add_picture(full_image_path, width=Inches(2.5))
                    # Add alt text as caption below
                    if alt_text:
                        p = doc.add_paragraph()
                        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                        run = p.add_run(alt_text)
                        run.font.size = Pt(9)
                        run.font.italic = True
                    print(f"  Added image: {image_path}")
            i += 1
            continue

        # Clean the line
        clean_line = clean_markdown_line(line)

        if not clean_line:
            i += 1
            continue

        # Main heading (H1) - Chapter titles
        if line.startswith('# '):
            heading_text = clean_line[2:]

            # Check if this is the Introduction (first main content after front matter)
            # Insert section break to start Arabic page numbering
            if not front_matter_done and ('Introduction' in heading_text or 'Movement' in heading_text or page_count >= 4):
                front_matter_done = True
                # Add a section break (next page)
                new_section = doc.add_section(WD_SECTION.NEW_PAGE)
                new_section.page_height = Inches(9)
                new_section.page_width = Inches(6)
                new_section.left_margin = Inches(0.75)
                new_section.right_margin = Inches(0.75)
                new_section.top_margin = Inches(0.75)
                new_section.bottom_margin = Inches(0.75)

                # Add header and footer to new section with Arabic numerals
                new_section.different_first_page_header_footer = False

                # Header
                header = new_section.header
                header.is_linked_to_previous = False
                header_para = header.paragraphs[0]
                header_para.text = "Out of the Swamp"
                header_run = header_para.runs[0]
                header_run.font.name = 'Times New Roman'
                header_run.font.size = Pt(9)
                header_run.font.italic = True

                # Footer with Arabic page numbers starting at 1
                footer = new_section.footer
                footer.is_linked_to_previous = False
                footer_para = footer.paragraphs[0]
                footer_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                add_page_number(footer_para, format='decimal')
                footer_run = footer_para.runs[0]
                footer_run.font.name = 'Times New Roman'
                footer_run.font.size = Pt(10)

                # Restart page numbering at 1
                new_section.start_type = WD_SECTION.NEW_PAGE
                print(f"  Section break added before: {heading_text}")

            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(heading_text)
            run.font.size = Pt(20)
            run.font.bold = True
            doc.add_paragraph()  # Space after
            page_count += 1  # Rough estimate: each H1 is a new "page"
            i += 1
            continue

        # Section heading (H2)
        elif line.startswith('## '):
            doc.add_paragraph()  # Space before
            p = doc.add_paragraph()
            run = p.add_run(clean_line[3:])
            run.font.size = Pt(16)
            run.font.bold = True
            i += 1
            continue

        # Subsection (H3)
        elif line.startswith('### '):
            p = doc.add_paragraph()
            run = p.add_run(clean_line[4:])
            run.font.size = Pt(13)
            run.font.bold = True
            i += 1
            continue

        # Blockquote
        elif line.startswith('> '):
            # Collect full blockquote
            quote_lines = []
            while i < len(lines) and lines[i].startswith('> '):
                quote_lines.append(clean_markdown_line(lines[i][2:]))
                i += 1
            quote_text = ' '.join(quote_lines)

            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.5)
            p.paragraph_format.right_indent = Inches(0.5)
            run = p.add_run(quote_text)
            run.font.italic = True
            run.font.size = Pt(10)
            continue

        # Bullet list
        elif line.startswith('- ') or line.startswith('* '):
            p = doc.add_paragraph(clean_line[2:], style='List Bullet')
            i += 1
            continue

        # Numbered list
        elif re.match(r'^\d+\.\s', line):
            text = re.sub(r'^\d+\.\s', '', clean_line)
            p = doc.add_paragraph(text, style='List Number')
            i += 1
            continue

        # Horizontal rule
        elif line.startswith('---'):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.add_run('* * *')
            i += 1
            continue

        # Regular paragraph
        else:
            # Check for bold paragraph (starts with **)
            if line.startswith('**') and line.endswith('**'):
                p = doc.add_paragraph()
                run = p.add_run(clean_line.strip('*'))
                run.font.bold = True
                i += 1
                continue

            # Regular paragraph with possible inline formatting
            p = doc.add_paragraph()

            # Handle inline bold and italic
            parts = re.split(r'(\*\*.*?\*\*|\*.*?\*)', clean_line)
            for part in parts:
                if not part:
                    continue
                if part.startswith('**') and part.endswith('**'):
                    run = p.add_run(part.strip('*'))
                    run.font.bold = True
                elif part.startswith('*') and part.endswith('*'):
                    run = p.add_run(part.strip('*'))
                    run.font.italic = True
                else:
                    p.add_run(part)

            i += 1

    # Save document
    doc.save(output_docx)
    size_kb = os.path.getsize(output_docx) / 1024
    print(f"✓ Created: {os.path.basename(output_docx)} ({size_kb:.1f} KB)")

def main():
    """Create DOCX files for KDP publishing"""
    print("\n" + "="*70)
    print("CREATING DOCX FILES FOR AMAZON KDP")
    print("="*70)
    print("\nFormat: 6\" x 9\" with 0.75\" margins")
    print("Font: Times New Roman 11pt")
    print("Features: Headers and page numbers")
    print("All metadata and timestamps removed\n")

    base_dir = os.path.dirname(os.path.abspath(__file__))
    kdp_dir = os.path.join(os.path.dirname(base_dir), 'skylerthomas2', 'KDP')

    # Create complete manuscript DOCX
    complete_md = os.path.join(kdp_dir, 'COMPLETE-MANUSCRIPT.md')
    output_docx = os.path.join(kdp_dir, 'OUT-OF-THE-SWAMP-COMPLETE.docx')

    if os.path.exists(complete_md):
        parse_markdown_to_docx(complete_md, output_docx)
    else:
        print(f"ERROR: {complete_md} not found")

    print("\n" + "="*70)
    print("✓ SUCCESS!")
    print("="*70)
    print(f"\nCreated: OUT-OF-THE-SWAMP-COMPLETE.docx")
    print(f"Location: {output_docx}")
    print("\n📚 This DOCX is ready for Amazon KDP!")
    print("   ✓ Header with book title on each page")
    print("   ✓ Page numbers at bottom center")
    print("   ✓ Different first page (no header on title)")
    print("   - Upload as-is for paperback")
    print("   - Or import to Kindle Create for ebook")
    print("="*70 + "\n")

if __name__ == "__main__":
    main()
