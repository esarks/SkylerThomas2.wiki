#!/usr/bin/env python3
"""
Sync Lyrics Script
Copies complete song lyrics from SkylerThomas2 backup files to skylerthomas2wiki files.

SAFETY FEATURES:
- Creates backup copies before modifying files
- Dry-run mode to preview changes without modifying anything
- Validates content before writing
"""

import os
import re
import shutil
from datetime import datetime

# Paths
BACKUP_DIR = "/Users/paulmarshall/Documents/GitHub/SkylerThomas2"
WIKI_DIR = "/Users/paulmarshall/Documents/GitHub/skylerthomas2wiki"

# Chapter mapping (backup file → wiki file)
CHAPTER_FILES = [
    "02_chapter-01-my-swamp-secular.md",
    "03_chapter-02-but-then-i-prayed-secular.md",
    "04_chapter-03-stop-decide-secular.md",
    "05_chapter-04-dying-changes-secular.md",
    "07_chapter-05-living-waters-edge-secular.md",
    "08_chapter-06-shadow-grace-secular.md",
    "09_chapter-07-amazing-grace-secular.md",
    "10_chapter-08-dig-deeper-secular.md",
    "12_chapter-09-unforced-rhythms-secular.md",
    "13_chapter-10-deep-roots-secular.md",
    "14_chapter-11-redemptions-story-secular.md",
    "15_chapter-12-nothing-wasted-secular.md",
    "16_chapter-13-devils-run-secular.md",
    "17_chapter-14-living-moment-secular.md",
]

def extract_lyrics_section(content):
    """Extract the complete lyrics section from backup file content."""
    # Look for "## Lyrics:" or "### Song:" section
    patterns = [
        r'(## Lyrics:.*?)(?=\n---\n|\n## [^L]|\Z)',
        r'(### Song:.*?)(?=\n---\n|\n## |\Z)',
    ]

    for pattern in patterns:
        match = re.search(pattern, content, re.DOTALL)
        if match:
            return match.group(1).strip()

    return None

def find_lyrics_insertion_point(content):
    """Find where to insert/replace lyrics in wiki file."""
    # Look for existing lyrics section
    patterns = [
        (r'## Lyrics:.*?(?=\n---\n|\n## [^L]|\Z)', 'existing'),
        (r'### Song:.*?(?=\n---\n|\n## |\Z)', 'existing'),
    ]

    for pattern, type in patterns:
        match = re.search(pattern, content, re.DOTALL)
        if match:
            return match.start(), match.end(), type

    # If no lyrics section found, look for "## Key Takeaways" to insert before it
    match = re.search(r'\n## Key Takeaways', content)
    if match:
        return match.start(), match.start(), 'insert'

    return None, None, None

def sync_lyrics(backup_file, wiki_file, dry_run=True, create_backup=True):
    """Sync lyrics from backup file to wiki file.

    Args:
        backup_file: Source file in SkylerThomas2 folder
        wiki_file: Destination file in skylerthomas2wiki folder
        dry_run: If True, only preview changes without writing
        create_backup: If True, create .backup file before modifying
    """
    backup_path = os.path.join(BACKUP_DIR, backup_file)
    wiki_path = os.path.join(WIKI_DIR, wiki_file)

    # Check if files exist
    if not os.path.exists(backup_path):
        print(f"  ⚠️  Backup file not found: {backup_file}")
        return False

    if not os.path.exists(wiki_path):
        print(f"  ⚠️  Wiki file not found: {wiki_file}")
        return False

    # Read backup file and extract lyrics
    with open(backup_path, 'r', encoding='utf-8') as f:
        backup_content = f.read()

    lyrics_section = extract_lyrics_section(backup_content)
    if not lyrics_section:
        print(f"  ⚠️  No lyrics found in backup: {backup_file}")
        return False

    # Read wiki file
    with open(wiki_path, 'r', encoding='utf-8') as f:
        wiki_content = f.read()

    # Find where to insert/replace lyrics
    start, end, insert_type = find_lyrics_insertion_point(wiki_content)

    if start is None:
        print(f"  ⚠️  Could not find insertion point in: {wiki_file}")
        return False

    # Replace or insert lyrics
    if insert_type == 'existing':
        # Replace existing lyrics section
        new_content = wiki_content[:start] + lyrics_section + wiki_content[end:]
        action = "REPLACE"
    else:
        # Insert before Key Takeaways
        new_content = wiki_content[:start] + "\n" + lyrics_section + "\n\n---" + wiki_content[start:]
        action = "INSERT"

    # Validate new content (basic sanity checks)
    if len(new_content) < len(wiki_content) * 0.5:
        print(f"  ⚠️  WARNING: New content suspiciously short. Skipping!")
        return False

    if dry_run:
        print(f"  🔍 DRY RUN: Would {action} lyrics section ({len(lyrics_section)} chars)")
        return True

    # Create backup before modifying
    if create_backup:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_copy = f"{wiki_path}.backup_{timestamp}"
        shutil.copy2(wiki_path, backup_copy)
        print(f"  💾 Backup created: {os.path.basename(backup_copy)}")

    # Write updated content
    try:
        with open(wiki_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"  📝 {action} completed")
    except Exception as e:
        print(f"  ❌ ERROR writing file: {e}")
        return False

    return True

def main():
    import sys

    # Check for command line arguments
    dry_run = "--dry-run" in sys.argv or "-d" in sys.argv
    no_backup = "--no-backup" in sys.argv
    auto_yes = "--yes" in sys.argv or "-y" in sys.argv

    print("🎵 Syncing Lyrics from Backup to Wiki Files\n")
    print(f"Backup folder: {BACKUP_DIR}")
    print(f"Wiki folder: {WIKI_DIR}")

    if dry_run:
        print(f"\n⚠️  DRY RUN MODE: No files will be modified")
        print(f"Remove --dry-run flag to actually sync lyrics\n")
    else:
        print(f"\n✅ LIVE MODE: Files will be modified")
        if not no_backup:
            print(f"💾 Backup copies will be created\n")
        else:
            print(f"⚠️  NO BACKUPS will be created\n")

        if not auto_yes:
            response = input("Continue? [y/N]: ")
            if response.lower() != 'y':
                print("Cancelled.")
                return
        else:
            print("Auto-confirmed with --yes flag")

    success_count = 0
    total_count = len(CHAPTER_FILES)

    for i, chapter_file in enumerate(CHAPTER_FILES, 1):
        chapter_num = i
        print(f"\n[{i}/{total_count}] Chapter {chapter_num}: {chapter_file}")

        if sync_lyrics(chapter_file, chapter_file, dry_run=dry_run, create_backup=not no_backup):
            if not dry_run:
                print(f"  ✅ Lyrics synced successfully")
            success_count += 1
        else:
            print(f"  ❌ Failed to sync lyrics")

    print(f"\n{'='*60}")
    if dry_run:
        print(f"🔍 Dry Run Complete: {success_count}/{total_count} chapters ready to sync")
        print(f"\nRun without --dry-run to actually sync the files")
    else:
        print(f"✨ Sync Complete: {success_count}/{total_count} chapters updated")
        print(f"\nBackup files saved with .backup_TIMESTAMP extension")
    print(f"{'='*60}\n")

    if success_count < total_count:
        print("⚠️  Some chapters had issues. Review the output above.")
    elif not dry_run:
        print("🎉 All lyrics successfully synced!")

if __name__ == "__main__":
    main()
