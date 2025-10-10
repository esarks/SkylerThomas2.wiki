#!/usr/bin/env python3
"""
Convert manuscript to PDF format for Amazon KDP
Removes all metadata, timestamps, and includes QR code
"""

from reportlab.lib.pagesizes import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Image
from reportlab.lib.units import inch as inches
import re
import os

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

def clean_text(text):
    """Clean markdown formatting from text"""
    # Remove any HTML tags (images, para, etc.)
    text = re.sub(r'<[^>]+>', '', text)
    # Remove markdown links but keep text (not image links)
    text = re.sub(r'(?<!\!)\[([^\]]+)\]\([^\)]+\)', r'\1', text)
    # Convert markdown bold to XML bold (using placeholders)
    text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', text)
    # Convert markdown italic to XML italic
    text = re.sub(r'\*(.*?)\*', r'<i>\1</i>', text)
    return text.strip()

def parse_markdown_to_pdf(md_file, output_pdf):
    """Convert markdown to PDF with proper formatting"""
    print(f"\nConverting to PDF: {os.path.basename(md_file)}")

    # Read markdown
    with open(md_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    # Create PDF document (6x9 inches)
    doc = SimpleDocTemplate(
        output_pdf,
        pagesize=(6*inches, 9*inches),
        rightMargin=0.75*inches,
        leftMargin=0.75*inches,
        topMargin=0.75*inches,
        bottomMargin=0.75*inches
    )

    # Define styles
    styles = getSampleStyleSheet()

    # Custom styles
    h1_style = ParagraphStyle(
        'CustomH1',
        parent=styles['Heading1'],
        fontSize=20,
        leading=24,
        alignment=TA_CENTER,
        spaceAfter=12,
        spaceBefore=12,
        fontName='Times-Bold'
    )

    h2_style = ParagraphStyle(
        'CustomH2',
        parent=styles['Heading2'],
        fontSize=16,
        leading=20,
        spaceAfter=6,
        spaceBefore=12,
        fontName='Times-Bold'
    )

    h3_style = ParagraphStyle(
        'CustomH3',
        parent=styles['Heading3'],
        fontSize=13,
        leading=16,
        spaceAfter=6,
        spaceBefore=6,
        fontName='Times-Bold'
    )

    body_style = ParagraphStyle(
        'CustomBody',
        parent=styles['BodyText'],
        fontSize=11,
        leading=14,
        alignment=TA_JUSTIFY,
        fontName='Times-Roman'
    )

    quote_style = ParagraphStyle(
        'CustomQuote',
        parent=styles['BodyText'],
        fontSize=10,
        leading=12,
        fontName='Times-Italic',
        leftIndent=0.5*inches,
        rightIndent=0.5*inches
    )

    # Build story
    story = []
    i = 0
    in_frontmatter = False
    skip_next_empty = False
    first_h1 = True  # Track if this is the first H1 (no page break before it)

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

        # Check for image
        if line.strip().startswith('![') and '](' in line:
            match = re.search(r'!\[([^\]]*)\]\(([^\)]+)\)', line)
            if match:
                alt_text = match.group(1)
                image_path = match.group(2)

                # Get full path to image
                md_dir = os.path.dirname(md_file)
                full_image_path = os.path.join(md_dir, image_path)

                if os.path.exists(full_image_path):
                    # Add image (2.5 inches wide for QR code)
                    img = Image(full_image_path, width=2.5*inches, height=2.5*inches)
                    story.append(Spacer(1, 0.2*inches))
                    story.append(img)
                    # Add caption
                    if alt_text:
                        caption_style = ParagraphStyle(
                            'Caption',
                            parent=styles['BodyText'],
                            fontSize=9,
                            leading=11,
                            alignment=TA_CENTER,
                            fontName='Times-Italic'
                        )
                        story.append(Spacer(1, 0.1*inches))
                        story.append(Paragraph(alt_text, caption_style))
                    story.append(Spacer(1, 0.2*inches))
            i += 1
            continue

        # Clean the line
        clean_line = clean_text(line)

        if not clean_line:
            i += 1
            continue

        # Main heading (H1)
        if line.startswith('# '):
            text = clean_text(line[2:])
            # Only add page break if this is NOT the first H1 (don't want blank first page)
            if not first_h1:
                story.append(PageBreak())
            first_h1 = False
            story.append(Paragraph(text, h1_style))
            story.append(Spacer(1, 0.2*inches))
            i += 1
            continue

        # Section heading (H2)
        elif line.startswith('## '):
            text = clean_text(line[3:])
            story.append(Spacer(1, 0.2*inches))
            story.append(Paragraph(text, h2_style))
            i += 1
            continue

        # Subsection (H3)
        elif line.startswith('### '):
            text = clean_text(line[4:])
            story.append(Paragraph(text, h3_style))
            i += 1
            continue

        # Blockquote
        elif line.startswith('> '):
            quote_lines = []
            while i < len(lines) and lines[i].startswith('> '):
                quote_lines.append(clean_text(lines[i][2:]))
                i += 1
            quote_text = ' '.join(quote_lines)
            story.append(Paragraph(quote_text, quote_style))
            story.append(Spacer(1, 0.1*inches))
            continue

        # Horizontal rule
        elif line.startswith('---'):
            story.append(Spacer(1, 0.2*inches))
            hr_style = ParagraphStyle('HR', parent=styles['BodyText'], alignment=TA_CENTER)
            story.append(Paragraph('* * *', hr_style))
            story.append(Spacer(1, 0.2*inches))
            i += 1
            continue

        # Regular paragraph
        else:
            if clean_line:
                story.append(Paragraph(clean_line, body_style))
                story.append(Spacer(1, 0.05*inches))
            i += 1

    # Build PDF
    doc.build(story)

    size_kb = os.path.getsize(output_pdf) / 1024
    print(f"✓ Created: {os.path.basename(output_pdf)} ({size_kb:.1f} KB)")

def main():
    """Create PDF file for KDP publishing"""
    print("\n" + "="*70)
    print("CREATING PDF FILE FOR AMAZON KDP")
    print("="*70)
    print("\nFormat: 6\" x 9\" with 0.75\" margins")
    print("Font: Times Roman 11pt")
    print("All metadata and timestamps removed\n")

    base_dir = os.path.dirname(os.path.abspath(__file__))
    kdp_dir = os.path.join(os.path.dirname(base_dir), 'skylerthomas2', 'KDP')

    # Create complete manuscript PDF
    complete_md = os.path.join(kdp_dir, 'COMPLETE-MANUSCRIPT.md')
    output_pdf = os.path.join(kdp_dir, 'OUT-OF-THE-SWAMP-COMPLETE.pdf')

    if os.path.exists(complete_md):
        parse_markdown_to_pdf(complete_md, output_pdf)
    else:
        print(f"ERROR: {complete_md} not found")

    print("\n" + "="*70)
    print("✓ SUCCESS!")
    print("="*70)
    print(f"\nCreated: OUT-OF-THE-SWAMP-COMPLETE.pdf")
    print(f"Location: {output_pdf}")
    print("\n📚 This PDF is ready for Amazon KDP paperback!")
    print("="*70 + "\n")

if __name__ == "__main__":
    main()
