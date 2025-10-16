#!/usr/bin/env python3
"""Replace references to 'the writing' or 'the blog' with 'the song in this chapter'"""

import os
import re

# Files to process (chapter files only)
files_to_process = [
    "02_chapter-01-my-swamp-secular.md",
    "03_chapter-02-but-then-i-prayed-secular.md",
    "04_chapter-03-stop-decide-secular.md",
    "07_chapter-05-living-waters-edge-secular.md",
    "08_chapter-06-shadow-grace-secular.md",
    "09_chapter-07-amazing-grace-secular.md",
    "10_chapter-08-dig-deeper-secular.md",
]

base_path = "/Users/paulmarshall/Documents/GitHub/skylerthomas2wiki"
changes = []

for filename in files_to_process:
    filepath = os.path.join(base_path, filename)

    if not os.path.exists(filepath):
        continue

    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    original = content

    # Pattern 1: "The writing that follows came from"
    content = re.sub(
        r'The writing that follows came from',
        'The song in this chapter came from',
        content
    )

    # Pattern 2: "The writing from the blog captures"
    content = re.sub(
        r'The writing from the blog captures',
        'The song lyrics capture',
        content
    )

    # Pattern 3: "The original writing from the blog captures"
    content = re.sub(
        r'The original writing from the blog captures',
        'The song lyrics in this chapter capture',
        content
    )

    # Pattern 4: "The blog devotional speaks to"
    content = re.sub(
        r'The blog devotional speaks to',
        'The song speaks to',
        content
    )

    if content != original:
        # Save the changes
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)

        # Record the changes for differences.md
        changes.append({
            'file': filename,
            'original': original,
            'modified': content
        })
        print(f"✓ Updated: {filename}")

# Create differences.md
if changes:
    diff_path = "/Users/paulmarshall/Documents/GitHub/skylerthomas2/differences.md"
    with open(diff_path, 'w', encoding='utf-8') as f:
        f.write("# Changes Made: Replaced 'the writing/blog' references\n\n")
        f.write("## Summary\n\n")
        f.write(f"Updated {len(changes)} files to replace references to 'the writing' or 'the blog' ")
        f.write("with 'the song in this chapter' or similar.\n\n")

        for change in changes:
            f.write(f"## {change['file']}\n\n")

            # Find the specific lines that changed
            orig_lines = change['original'].split('\n')
            new_lines = change['modified'].split('\n')

            for i, (orig, new) in enumerate(zip(orig_lines, new_lines)):
                if orig != new:
                    f.write(f"**Line ~{i+1}:**\n\n")
                    f.write(f"**Before:**\n```\n{orig}\n```\n\n")
                    f.write(f"**After:**\n```\n{new}\n```\n\n")
                    f.write("---\n\n")

    print(f"\n✓ Created differences.md at: {diff_path}")
    print(f"\nTotal files updated: {len(changes)}")
else:
    print("\nNo changes needed.")
