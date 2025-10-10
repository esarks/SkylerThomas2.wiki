#!/usr/bin/env python3
"""
Combine all book content into a single manuscript file for KDP
"""

import os

def combine_manuscript():
    """Combine all content files in order"""

    base_dir = os.path.dirname(os.path.abspath(__file__))
    kdp_dir = os.path.join(os.path.dirname(base_dir), 'skylerthomas2', 'KDP')

    # Define the order of files
    file_order = [
        '00_title-page.md',
        '00_copyright-page.md',
        '00_dedication.md',
        '00_table-of-contents.md',
        '00_introduction-secular.md',
        '01_movement-1-swamp-intro-secular.md',
        '02_chapter-01-my-swamp-secular.md',
        '03_chapter-02-but-then-i-prayed-secular.md',
        '04_chapter-03-stop-decide-secular.md',
        '05_chapter-04-dying-changes-secular.md',
        '06_movement-2-waters-edge-intro-secular.md',
        '07_chapter-05-living-waters-edge-secular.md',
        '08_chapter-06-shadow-grace-secular.md',
        '09_chapter-07-amazing-grace-secular.md',
        '10_chapter-08-dig-deeper-secular.md',
        '11_movement-3-unforced-rhythms-intro-secular.md',
        '12_chapter-09-unforced-rhythms-secular.md',
        '13_chapter-10-deep-roots-secular.md',
        '14_chapter-11-redemptions-story-secular.md',
        '15_chapter-12-nothing-wasted-secular.md',
        '16_chapter-13-devils-run-secular.md',
        '17_chapter-14-living-moment-secular.md',
        '99_epilogue.md',
        '99_about-author.md',
        '99_acknowledgments.md',
        '99_how-to-access-songs.md',
    ]

    print("\n" + "="*70)
    print("CREATING COMPLETE MANUSCRIPT")
    print("="*70)

    combined_content = []

    for filename in file_order:
        filepath = os.path.join(base_dir, filename)

        if not os.path.exists(filepath):
            print(f"⚠ Warning: {filename} not found, skipping...")
            continue

        print(f"Adding: {filename}")

        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        # Add the content
        combined_content.append(content)

        # Add page break between sections
        combined_content.append("\n\n---\n\n")

    # Write the complete manuscript
    output_file = os.path.join(kdp_dir, 'COMPLETE-MANUSCRIPT.md')
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(combined_content))

    size_kb = os.path.getsize(output_file) / 1024
    print(f"\n✓ Created: COMPLETE-MANUSCRIPT.md ({size_kb:.1f} KB)")
    print(f"Location: {output_file}")
    print("="*70 + "\n")

if __name__ == "__main__":
    combine_manuscript()
