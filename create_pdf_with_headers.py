#!/usr/bin/env python3
"""
Convert manuscript to PDF format for Amazon KDP
With headers and page numbers
"""

from reportlab.lib.pagesizes import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Image, PageTemplate, Frame, Table, TableStyle, KeepTogether
from reportlab.lib.units import inch as inches
from reportlab.lib import colors
from reportlab.pdfgen import canvas
import re
import os

# Global chapter tracker - will be updated as we build the document
chapter_tracker = {"current_chapter": "How I Found Truth", "page_map": {}}

from reportlab.platypus.flowables import Flowable

class ChapterMarker(Flowable):
    """Invisible flowable that marks chapter starts for headers"""
    def __init__(self, chapter_title):
        Flowable.__init__(self)
        self.chapter_title = chapter_title
        self.width = 0
        self.height = 0

    def draw(self):
        """Called when actually drawn - updates canvas chapter map"""
        page_num = self.canv._pageNumber
        self.canv.chapter_map[page_num] = self.chapter_title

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

class NumberedCanvas(canvas.Canvas):
    """Custom canvas for adding headers and page numbers"""
    def __init__(self, *args, **kwargs):
        canvas.Canvas.__init__(self, *args, **kwargs)
        self._saved_page_states = []
        self.chapter_map = {}  # Maps page numbers to chapter titles

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        """Add page numbers and headers to all pages"""
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def draw_page_decorations(self, page_count):
        """Draw headers and page numbers"""
        page_num = self._pageNumber

        # Front matter: pages 1-5 (title, copyright, dedication, TOC, etc.)
        # Use lowercase Roman numerals, no headers
        if page_num <= 5:
            self.setFont('Times-Roman', 10)
            # Convert to lowercase Roman numerals
            roman_nums = ['', 'i', 'ii', 'iii', 'iv', 'v']
            if page_num < len(roman_nums):
                self.drawCentredString(3*inches, 0.5*inches, roman_nums[page_num])
            return

        # Main content: page 6+
        # Use Arabic numerals starting from 1, with headers
        content_page_num = page_num - 5  # Reset to 1 for page 6

        # Page number at bottom center
        self.setFont('Times-Roman', 10)
        self.drawCentredString(3*inches, 0.5*inches, str(content_page_num))

        # Find the chapter title for this page
        chapter_title = "Out of the Swamp: How I Found Truth"  # Default
        for pg in sorted([p for p in self.chapter_map.keys() if p <= page_num], reverse=True):
            if pg <= page_num:
                chapter_title = self.chapter_map[pg]
                break

        # Header at top - show chapter title on all pages
        # Use smaller font for long titles
        if len(chapter_title) > 50:
            self.setFont('Times-Italic', 8)
        else:
            self.setFont('Times-Italic', 9)

        # Don't truncate - let smaller font handle it
        # Center the chapter title
        self.drawCentredString(3*inches, 8.5*inches, chapter_title)

def parse_markdown_to_pdf(md_file, output_pdf):
    """Convert markdown to PDF with proper formatting"""
    print(f"\nConverting to PDF: {os.path.basename(md_file)}")

    # Read markdown
    with open(md_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    # Create PDF document (6x9 inches) with custom canvas
    doc = SimpleDocTemplate(
        output_pdf,
        pagesize=(6*inches, 9*inches),
        rightMargin=0.75*inches,
        leftMargin=0.75*inches,
        topMargin=1*inches,  # Increased for header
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
        fontSize=11,
        leading=14,
        fontName='Times-Italic',
        leftIndent=0.5*inches,
        rightIndent=0.5*inches
    )

    bullet_style = ParagraphStyle(
        'CustomBullet',
        parent=styles['BodyText'],
        fontSize=11,
        leading=14,
        alignment=TA_LEFT,  # Left align, not justified
        fontName='Times-Roman',
        leftIndent=0.25*inches,
        bulletIndent=0.1*inches
    )

    lyrics_style = ParagraphStyle(
        'Lyrics',
        parent=styles['BodyText'],
        fontSize=11,
        leading=13,  # Tighter line spacing for lyrics
        alignment=TA_LEFT,
        fontName='Times-Roman',
        leftIndent=0.25*inches
    )

    # Build story
    story = []
    i = 0
    in_frontmatter = False
    skip_next_empty = False
    first_h1 = True  # Track if this is the first H1 (no page break before it)
    in_lyrics = False  # Track if we're in a lyrics section
    just_added_pagebreak = False  # Track if we just added a page break to avoid double breaks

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

        # Skip LaTeX page numbering commands (they're just markers, we handle numbering ourselves)
        if line.strip().startswith('\\pagenumbering'):
            i += 1
            continue

        # Page break command (check early, before any text processing)
        if line.strip() == '\\newpage' or line.strip() == 'ewpage':
            story.append(PageBreak())
            just_added_pagebreak = True
            i += 1
            continue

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
                    # Add image (1.5 inches wide for QR code)
                    img = Image(full_image_path, width=1.5*inches, height=1.5*inches)
                    story.append(Spacer(1, 0.1*inches))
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

            # Always add page break before "About the Author"
            if 'About the Author' in text:
                story.append(PageBreak())
                just_added_pagebreak = False
            # Only add page break if this is NOT the first H1 AND we didn't just add one
            elif not first_h1 and not just_added_pagebreak:
                story.append(PageBreak())
                just_added_pagebreak = False

            first_h1 = False

            # Add chapter marker for Introduction, Epilogue, and About the Author
            if 'Introduction' in text or 'Epilogue' in text or 'About' in text:
                story.append(ChapterMarker(text))

            story.append(Paragraph(text, h1_style))
            story.append(Spacer(1, 0.2*inches))
            i += 1
            continue

        # Section heading (H2)
        elif line.startswith('## '):
            text = clean_text(line[3:])

            # Check if this is a lyrics section
            if 'Lyrics:' in text or 'Lyrics -' in text:
                in_lyrics = True
            else:
                in_lyrics = False  # Exit lyrics mode when we hit a new section

            story.append(Spacer(1, 0.2*inches))
            story.append(Paragraph(text, h2_style))
            i += 1
            continue

        # Subsection (H3)
        elif line.startswith('### '):
            text = clean_text(line[4:])

            # Add chapter marker for headers if this is a chapter or movement heading
            if 'Chapter' in text or 'Movement' in text or 'MOVEMENT' in text:
                story.append(ChapterMarker(text))

            story.append(Paragraph(text, h3_style))
            i += 1
            continue

        # Blockquote
        elif line.startswith('>'):
            quote_lines = []
            while i < len(lines) and lines[i].startswith('>'):
                # Handle both "> text" and standalone ">"
                if lines[i].strip() == '>':
                    quote_lines.append('')  # Empty line in quote
                else:
                    quote_lines.append(clean_text(lines[i][2:]))
                i += 1
            # Join with line breaks for multi-line quotes, filter out empty strings
            quote_text = ' '.join([line for line in quote_lines if line])
            story.append(Paragraph(quote_text, quote_style))
            story.append(Spacer(1, 0.1*inches))
            continue

        # Horizontal rule (but not table separators)
        elif line.startswith('---') and not line.startswith('|'):
            story.append(Spacer(1, 0.2*inches))
            hr_style = ParagraphStyle('HR', parent=styles['BodyText'], alignment=TA_CENTER)
            story.append(Paragraph('* * *', hr_style))
            story.append(Spacer(1, 0.2*inches))
            i += 1
            continue

        # Markdown table
        elif line.startswith('|'):
            table_data = []
            # Collect table rows
            while i < len(lines) and lines[i].strip().startswith('|'):
                row = lines[i].strip()
                # Skip separator rows (like |----|-----|)
                if not re.match(r'^\|[\s\-:|]+\|$', row):
                    # Split by | and clean up cells
                    cells = [cell.strip() for cell in row.split('|')[1:-1]]
                    # Remove markdown bold (**text**)
                    cells = [re.sub(r'\*\*(.*?)\*\*', r'\1', cell) for cell in cells]
                    table_data.append(cells)
                i += 1

            if table_data:
                # Create table with ReportLab
                # First row is header
                table = Table(table_data, colWidths=[2.15*inches, 2.15*inches])

                # Style the table
                table.setStyle(TableStyle([
                    # Header row styling
                    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Times-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 11),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    # Body styling
                    ('FONTNAME', (0, 1), (-1, -1), 'Times-Roman'),
                    ('FONTSIZE', (0, 1), (-1, -1), 11),
                    ('TOPPADDING', (0, 1), (-1, -1), 6),
                    ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
                    ('LEFTPADDING', (0, 0), (-1, -1), 6),
                    ('RIGHTPADDING', (0, 0), (-1, -1), 6),
                    # Grid
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
                    # Alternating row colors
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
                ]))

                # Keep table together on one page
                table_elements = [
                    Spacer(1, 0.1*inches),
                    table,
                    Spacer(1, 0.1*inches)
                ]
                story.append(KeepTogether(table_elements))
            continue

        # Bullet list item
        elif clean_line.startswith('- '):
            bullet_text = clean_line[2:]  # Remove "- " prefix
            bullet_para = Paragraph('• ' + bullet_text, bullet_style)
            story.append(bullet_para)
            story.append(Spacer(1, 0.05*inches))
            i += 1
            continue

        # Regular paragraph
        else:
            if clean_line:
                # Use lyrics style for single-spacing in lyrics sections
                if in_lyrics:
                    story.append(Paragraph(clean_line, lyrics_style))
                    # No spacer for lyrics - single spaced
                else:
                    story.append(Paragraph(clean_line, body_style))
                    story.append(Spacer(1, 0.05*inches))
            i += 1

    # Build PDF with custom canvas
    doc.build(story, canvasmaker=NumberedCanvas)

    size_kb = os.path.getsize(output_pdf) / 1024
    print(f"✓ Created: {os.path.basename(output_pdf)} ({size_kb:.1f} KB)")

def main():
    """Create PDF file for KDP publishing"""
    print("\n" + "="*70)
    print("CREATING PDF FILE FOR AMAZON KDP")
    print("="*70)
    print("\nFormat: 6\" x 9\" with 0.75\" margins")
    print("Font: Times Roman 11pt")
    print("Features: Headers and page numbers")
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
    print("   ✓ Headers on each page")
    print("   ✓ Page numbers at bottom center")
    print("="*70 + "\n")

if __name__ == "__main__":
    main()
