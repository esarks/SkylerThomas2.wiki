#!/usr/bin/env python3
"""
Generate QR codes for all 14 songs and add them to chapter files
"""

import qrcode
import os
import re

# Song data from each chapter - QR codes point to full MP3 URLs
songs = [
    {
        'file': '02_chapter-01-my-swamp-secular.md',
        'chapter': 1,
        'name': 'I Will Rise',
        'url': 'https://www.skylerthomas.com/wp-content/uploads/2025/03/I-Will-Rise-Duet.mp3',
        'qr_file': 'qr-ch01-i-will-rise.png'
    },
    {
        'file': '03_chapter-02-but-then-i-prayed-secular.md',
        'chapter': 2,
        'name': 'But Then I Prayed',
        'url': 'https://www.skylerthomas.com/wp-content/uploads/2025/01/But-then-I-Prayed-Female.mp3',
        'qr_file': 'qr-ch02-but-then-i-prayed.png'
    },
    {
        'file': '04_chapter-03-stop-decide-secular.md',
        'chapter': 3,
        'name': 'STOP!! And Make a Decision',
        'url': 'https://www.skylerthomas.com/wp-content/uploads/2024/12/STOP-a-Rap.mp3',
        'qr_file': 'qr-ch03-stop.png'
    },
    {
        'file': '05_chapter-04-dying-changes-secular.md',
        'chapter': 4,
        'name': 'Dying Changes Everything',
        'url': 'https://www.skylerthomas.com/wp-content/uploads/2025/10/Dying-Changes-Everything.mp3',
        'qr_file': 'qr-ch04-dying-changes.png'
    },
    {
        'file': '07_chapter-05-living-waters-edge-secular.md',
        'chapter': 5,
        'name': 'Living Waters Edge',
        'url': 'https://www.skylerthomas.com/wp-content/uploads/2024/12/Miracle.mp3',
        'qr_file': 'qr-ch05-living-waters-edge.png'
    },
    {
        'file': '08_chapter-06-shadow-grace-secular.md',
        'chapter': 6,
        'name': 'In the Shadow of Your Grace',
        'url': 'https://www.skylerthomas.com/wp-content/uploads/2025/03/Shadow-of-Your-Grace-Duet.mp3',
        'qr_file': 'qr-ch06-shadow-grace.png'
    },
    {
        'file': '09_chapter-07-amazing-grace-secular.md',
        'chapter': 7,
        'name': 'Amazing Grace',
        'url': 'https://www.skylerthomas.com/wp-content/uploads/2025/02/Amazing-Grace-Female-Remastered.mp3',
        'qr_file': 'qr-ch07-amazing-grace.png'
    },
    {
        'file': '10_chapter-08-dig-deeper-secular.md',
        'chapter': 8,
        'name': 'Dig a Little Deeper',
        'url': 'https://www.skylerthomas.com/wp-content/uploads/2025/10/Dig-a-Little-Deeper.mp3',
        'qr_file': 'qr-ch08-dig-deeper.png'
    },
    {
        'file': '12_chapter-09-unforced-rhythms-secular.md',
        'chapter': 9,
        'name': 'Mindful Bliss of Grace',
        'url': 'https://www.skylerthomas.com/wp-content/uploads/2025/01/Mindful-Bliss-Female.mp3',
        'qr_file': 'qr-ch09-mindful-bliss.png'
    },
    {
        'file': '13_chapter-10-deep-roots-secular.md',
        'chapter': 10,
        'name': 'I Will Trust You Lord',
        'url': 'https://www.skylerthomas.com/wp-content/uploads/2025/02/I-Will-Trust-You-Lord.mp3',
        'qr_file': 'qr-ch10-trust-you-lord.png'
    },
    {
        'file': '14_chapter-11-redemptions-story-secular.md',
        'chapter': 11,
        'name': 'Redemption Story',
        'url': 'https://www.skylerthomas.com/wp-content/uploads/2024/12/Redemption-Story-Female.mp3',
        'qr_file': 'qr-ch11-redemption-story.png'
    },
    {
        'file': '15_chapter-12-nothing-wasted-secular.md',
        'chapter': 12,
        'name': 'Nothing is Wasted',
        'url': 'https://www.skylerthomas.com/wp-content/uploads/2025/08/Nothing-is-Wasted-Remastered.mp3',
        'qr_file': 'qr-ch12-nothing-wasted.png'
    },
    {
        'file': '16_chapter-13-devils-run-secular.md',
        'chapter': 13,
        'name': "Devil's On The Run",
        'url': 'https://www.skylerthomas.com/wp-content/uploads/2025/07/Devils-On-The-Run-III-Remix-Remastered-Remix.mp3',
        'qr_file': 'qr-ch13-devils-run.png'
    },
    {
        'file': '17_chapter-14-living-moment-secular.md',
        'chapter': 14,
        'name': 'This Moment is Enough',
        'url': 'https://www.skylerthomas.com/wp-content/uploads/2025/09/This-Moment-is-Enough.mp3',
        'qr_file': 'qr-ch14-this-moment.png'
    },
]

def generate_qr_code(url, output_path, song_name):
    """Generate a QR code for a URL"""
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=4,
    )
    qr.add_data(url)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")
    img.save(output_path)
    print(f"  ✓ Created QR code: {song_name}")

def add_qr_to_chapter(filepath, qr_filename, song_url):
    """Add QR code image after the song link in the chapter"""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # Find the song link line
    # Pattern: [Song Name](url.mp3)
    pattern = r'(\[([^\]]+)\]\(' + re.escape(song_url) + r'\))'

    match = re.search(pattern, content)
    if match:
        song_link = match.group(0)

        # Add QR code right after the song link
        qr_markdown = f'\n\n![Scan to listen: {match.group(2)}]({qr_filename})\n'

        # Check if QR code already exists
        if qr_filename not in content:
            # Replace the song link with song link + QR code
            new_content = content.replace(song_link, song_link + qr_markdown)

            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(new_content)

            return True
        else:
            print(f"  (QR already exists in {os.path.basename(filepath)})")
            return False
    else:
        print(f"  ✗ Could not find song link in {os.path.basename(filepath)}")
        return False

def main():
    print("\n" + "="*70)
    print("GENERATING QR CODES FOR ALL 14 SONGS")
    print("="*70)

    base_dir = os.path.dirname(os.path.abspath(__file__))

    total_created = 0
    total_added = 0

    for song in songs:
        print(f"\nChapter {song['chapter']}: {song['name']}")

        # Generate QR code
        qr_path = os.path.join(base_dir, song['qr_file'])
        generate_qr_code(song['url'], qr_path, song['name'])
        total_created += 1

        # Add to chapter markdown
        chapter_path = os.path.join(base_dir, song['file'])
        if os.path.exists(chapter_path):
            if add_qr_to_chapter(chapter_path, song['qr_file'], song['url']):
                print(f"  ✓ Added QR to {song['file']}")
                total_added += 1
        else:
            print(f"  ✗ Chapter file not found: {song['file']}")

    print("\n" + "="*70)
    print(f"✓ Created {total_created} QR codes")
    print(f"✓ Added {total_added} QR codes to chapters")
    print("="*70 + "\n")

if __name__ == "__main__":
    main()
