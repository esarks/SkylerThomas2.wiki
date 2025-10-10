#!/usr/bin/env python3
"""
Create EPUB file for Kindle/ebook publishing
Amazon KDP accepts EPUB and converts it automatically
"""

from ebooklib import epub
import re
import os

def parse_markdown_to_chapters(md_content):
    """Parse markdown into chapters"""
    # Split by H1 headers (chapter markers)
    sections = []
    current_section = {'title': '', 'content': []}

    lines = md_content.split('\n')
    for line in lines:
        # Skip metadata
        if line.startswith('---') or line.startswith('wp_post_id:') or line.startswith('last_updated:'):
            continue
        if line.startswith('*Last updated:'):
            continue

        # Main chapter heading (H1)
        if line.startswith('# '):
            if current_section['content']:
                sections.append(current_section)
            current_section = {'title': line[2:].strip(), 'content': []}
        else:
            current_section['content'].append(line)

    # Add final section
    if current_section['content']:
        sections.append(current_section)

    return sections

def markdown_to_html(md_text):
    """Convert simple markdown to HTML"""
    html = []
    lines = md_text.split('\n')
    in_para = False
    in_quote = False

    for line in lines:
        line = line.rstrip()

        # Skip empty
        if not line:
            if in_para:
                html.append('</p>')
                in_para = False
            if in_quote:
                html.append('</blockquote>')
                in_quote = False
            continue

        # H2
        if line.startswith('## '):
            if in_para:
                html.append('</p>')
                in_para = False
            html.append(f'<h2>{line[3:]}</h2>')
        # H3
        elif line.startswith('### '):
            if in_para:
                html.append('</p>')
                in_para = False
            html.append(f'<h3>{line[4:]}</h3>')
        # Blockquote
        elif line.startswith('> '):
            if not in_quote:
                if in_para:
                    html.append('</p>')
                    in_para = False
                html.append('<blockquote>')
                in_quote = True
            html.append(f'<p>{line[2:]}</p>')
        # Bullet
        elif line.startswith('- ') or line.startswith('* '):
            if in_para:
                html.append('</p>')
                in_para = False
            html.append(f'<li>{line[2:]}</li>')
        # Horizontal rule
        elif line.startswith('---'):
            if in_para:
                html.append('</p>')
                in_para = False
            html.append('<hr/>')
        # Image
        elif line.strip().startswith('!['):
            if in_para:
                html.append('</p>')
                in_para = False
            # Extract image: ![alt](path)
            match = re.search(r'!\[([^\]]*)\]\(([^\)]+)\)', line)
            if match:
                alt_text = match.group(1)
                image_path = match.group(2)
                # Convert to EPUB-friendly image reference
                # Map the image filename to the EPUB path
                if 'songs-qr-code.png' in image_path:
                    image_path = 'images/songs-qr-code.png'
                html.append(f'<div style="text-align:center;"><img src="{image_path}" alt="{alt_text}" style="max-width:50%;"/></div>')
                if alt_text:
                    html.append(f'<p style="text-align:center;font-style:italic;font-size:0.9em;">{alt_text}</p>')
        # Bold paragraph start
        elif line.startswith('**'):
            if in_para:
                html.append('</p>')
            html.append(f'<p><strong>{line.strip("*")}</strong></p>')
            in_para = False
        # Regular paragraph
        else:
            if not in_para and not in_quote:
                html.append('<p>')
                in_para = True
            html.append(line + ' ')

    if in_para:
        html.append('</p>')
    if in_quote:
        html.append('</blockquote>')

    html_text = '\n'.join(html)

    # Clean up formatting
    html_text = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', html_text)
    html_text = re.sub(r'\*(.*?)\*', r'<em>\1</em>', html_text)
    html_text = re.sub(r'\[(.*?)\]\((.*?)\)', r'<a href="\2">\1</a>', html_text)

    return html_text

def create_epub():
    """Create EPUB file from manuscript"""
    print("\n" + "="*70)
    print("CREATING EPUB FILE FOR KINDLE/EBOOK PUBLISHING")
    print("="*70)

    # Read manuscript
    base_dir = os.path.dirname(os.path.abspath(__file__))
    kdp_dir = os.path.join(os.path.dirname(base_dir), 'skylerthomas2', 'KDP')
    md_file = os.path.join(kdp_dir, 'COMPLETE-MANUSCRIPT.md')

    print(f"\nReading: {os.path.basename(md_file)}")

    with open(md_file, 'r', encoding='utf-8') as f:
        md_content = f.read()

    # Parse into sections
    sections = parse_markdown_to_chapters(md_content)
    print(f"Found {len(sections)} sections")

    # Create EPUB
    book = epub.EpubBook()

    # Metadata
    book.set_identifier('isbn979-8-218-83354-1')
    book.set_title('Out of the Swamp: How I Found Truth')
    book.add_author('Skyler Thomas')
    book.set_language('en')
    book.add_metadata('DC', 'description', 'A Wayfarer\'s Journey Through Grace')

    # Add CSS
    style = '''
    body { font-family: Georgia, serif; line-height: 1.6; margin: 1em; }
    h1 { font-size: 2em; text-align: center; margin: 2em 0 1em 0; page-break-before: always; }
    h2 { font-size: 1.5em; margin: 1.5em 0 0.5em 0; }
    h3 { font-size: 1.2em; margin: 1em 0 0.5em 0; }
    p { text-align: justify; margin: 0.5em 0; text-indent: 1em; }
    blockquote { margin: 1em 2em; font-style: italic; }
    blockquote p { text-indent: 0; }
    li { margin: 0.3em 0; }
    hr { margin: 2em 0; }
    '''

    default_css = epub.EpubItem(
        uid="style_default",
        file_name="style/default.css",
        media_type="text/css",
        content=style
    )
    book.add_item(default_css)

    # Add QR code image if it exists
    qr_code_path = os.path.join(base_dir, 'songs-qr-code.png')
    if os.path.exists(qr_code_path):
        with open(qr_code_path, 'rb') as img_file:
            img_content = img_file.read()

        qr_image = epub.EpubItem(
            uid="qr_code",
            file_name="images/songs-qr-code.png",
            media_type="image/png",
            content=img_content
        )
        book.add_item(qr_image)
        print("  Added QR code image to EPUB")

    # Create chapters
    chapters = []
    spine = ['nav']

    for i, section in enumerate(sections):
        if not section['title']:
            continue

        # Create chapter
        chapter_html = markdown_to_html('\n'.join(section['content']))

        c = epub.EpubHtml(
            title=section['title'],
            file_name=f'chap_{i:02d}.xhtml',
            lang='en'
        )
        c.content = f'<h1>{section["title"]}</h1>\n{chapter_html}'
        c.add_item(default_css)

        book.add_item(c)
        chapters.append(c)
        spine.append(c)

        print(f"  Added: {section['title'][:60]}")

    # Table of contents
    book.toc = tuple(chapters)

    # Add navigation files
    book.add_item(epub.EpubNcx())
    book.add_item(epub.EpubNav())

    # Spine
    book.spine = spine

    # Write EPUB
    output_file = os.path.join(kdp_dir, 'OUT-OF-THE-SWAMP.epub')
    epub.write_epub(output_file, book, {})

    # Get file size
    size_kb = os.path.getsize(output_file) / 1024

    print("\n" + "="*70)
    print("✓ SUCCESS!")
    print("="*70)
    print(f"\nCreated: OUT-OF-THE-SWAMP.epub")
    print(f"Size: {size_kb:.1f} KB")
    print(f"Location: {output_file}")
    print(f"\n📚 This EPUB is ready to upload to Amazon KDP!")
    print("   KDP will automatically convert EPUB to Kindle format.")
    print("="*70 + "\n")

if __name__ == "__main__":
    create_epub()
