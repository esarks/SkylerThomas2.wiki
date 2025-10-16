#!/usr/bin/env python3
"""
Remove empty section headings from all chapter files
"""
import re
import glob

def remove_empty_sections(filename):
    """Remove section headings that have no content before the next heading"""

    with open(filename, 'r', encoding='utf-8') as f:
        content = f.read()

    original_content = content

    # Pattern: ## heading followed immediately by another ## heading (with only whitespace/newlines between)
    # This regex finds two consecutive ## headings with only whitespace between them
    pattern = r'## ([^\n]+)\n+(?=## )'

    # Find all matches
    matches = list(re.finditer(pattern, content))

    if matches:
        print(f"\n{filename}:")
        for match in matches:
            print(f"  Removing empty section: ## {match.group(1)}")

        # Remove the empty sections
        content = re.sub(pattern, '', content)

    # Write back if changed
    if content != original_content:
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(content)
        return len(matches)

    return 0

def main():
    """Process all chapter and movement files"""

    # Get all relevant files
    chapter_files = sorted(glob.glob('*chapter*.md') + glob.glob('*movement*.md'))

    total_removed = 0

    print("\n" + "="*70)
    print("REMOVING EMPTY SECTIONS")
    print("="*70)

    for filename in chapter_files:
        removed = remove_empty_sections(filename)
        total_removed += removed

    print("\n" + "="*70)
    print(f"Total empty sections removed: {total_removed}")
    print("="*70 + "\n")

if __name__ == "__main__":
    main()
