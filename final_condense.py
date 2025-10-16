#!/usr/bin/env python3
"""
Final aggressive condensing to save 10 more pages
"""
import re
import glob

def final_condense(filename):
    """Apply final condensing to save ~10 more pages"""

    with open(filename, 'r', encoding='utf-8') as f:
        content = f.read()

    original_lines = len(content.split('\n'))

    # Pattern 1: Drastically reduce lyrics - keep only Verse 1, Chorus, and Outro
    def condense_lyrics(match):
        header = match.group(1)
        body = match.group(2)

        # Extract only specific sections
        verse1 = re.search(r'\*\*\[Verse 1\]\*\*\s*\n((?:(?!\*\*\[).)*)', body, re.DOTALL)
        chorus = re.search(r'\*\*\[Chorus\]\*\*\s*\n((?:(?!\*\*\[).)*)', body, re.DOTALL)
        outro = re.search(r'\*\*\[(?:Outro|Bridge)\]\*\*\s*\n((?:(?!\*\*\[).)*)', body, re.DOTALL)

        result = header
        if verse1:
            result += "**[Verse 1]**\n" + verse1.group(1).strip() + "\n\n"
        if chorus:
            result += "**[Chorus]**\n" + chorus.group(1).strip() + "\n\n"
        if outro:
            result += "**[Outro]**\n" + outro.group(1).strip() + "\n\n"

        return result + "---\n"

    lyrics_pattern = r'(## Lyrics:.*?\n)((?:(?!^##).)*?)(?=^##|\Z)'
    content = re.sub(lyrics_pattern, condense_lyrics, content, flags=re.MULTILINE | re.DOTALL)

    # Pattern 2: Condense Stories sections - keep only first 2 paragraphs per story
    def condense_stories(match):
        header = match.group(1)
        body = match.group(2)

        # Split into individual stories (marked by **Story Name**)
        stories = re.split(r'(\*\*[^*]+\*\*\s*\([^)]+\))', body)

        result = header
        for i in range(1, len(stories), 2):
            if i < len(stories):
                story_title = stories[i]
                story_body = stories[i+1] if i+1 < len(stories) else ""

                # Keep only first 2 paragraphs
                paragraphs = [p.strip() for p in story_body.split('\n\n') if p.strip() and not p.strip().startswith('>')]
                kept_paragraphs = paragraphs[:2] if len(paragraphs) > 2 else paragraphs

                result += story_title + "\n\n"
                if kept_paragraphs:
                    result += '\n\n'.join(kept_paragraphs) + "\n\n"

        return result

    stories_pattern = r'(## Stories.*?\n)((?:(?!^##).)*?)(?=^##|\Z)'
    content = re.sub(stories_pattern, condense_stories, content, flags=re.MULTILINE | re.DOTALL)

    # Pattern 3: Reduce Reflections sections - keep only first 3 questions
    def condense_reflections(match):
        header = match.group(1)
        body = match.group(2)

        # Find numbered questions (1., 2., 3., etc.)
        questions = re.split(r'\n\d+\.', body)

        if len(questions) <= 4:  # Header is questions[0], so 4 means 3 questions
            return header + body

        # Keep first 3 questions
        result = header + questions[0]  # Keep any intro text
        for i in range(1, min(4, len(questions))):
            result += f"\n{i}." + questions[i]

        return result + "\n"

    reflections_pattern = r'(## Reflections.*?\n)((?:(?!^##).)*?)(?=^##|\Z)'
    content = re.sub(reflections_pattern, condense_reflections, content, flags=re.MULTILINE | re.DOTALL)

    # Pattern 4: Remove Practice sections headers and content (keep only heading for reference)
    practice_pattern = r'(##.*?Practice.*?\n)(?:(?!^##).)*'
    content = re.sub(practice_pattern, r'\1\n*(Practice exercises removed for brevity)*\n\n', content, flags=re.MULTILINE | re.DOTALL)

    # Pattern 5: Condense "An Invitation" sections to 3 paragraphs
    def condense_invitation(match):
        header = match.group(1)
        body = match.group(2)

        paragraphs = [p.strip() for p in body.split('\n\n') if p.strip()]

        if len(paragraphs) <= 3:
            return header + body

        kept = paragraphs[:3]
        return header + '\n\n'.join(kept) + '\n\n'

    invitation_pattern = r'(\*\*An Invitation.*?\*\*\s*\n)((?:(?!\*\*|^##).)*?)(?=\*\*|^##|\Z)'
    content = re.sub(invitation_pattern, condense_invitation, content, flags=re.MULTILINE | re.DOTALL)

    # Write back
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(content)

    final_lines = len(content.split('\n'))
    saved = original_lines - final_lines

    return saved

def main():
    """Process all chapter files"""

    # Get all chapter files
    chapter_files = sorted(glob.glob('*chapter*.md') + glob.glob('*movement*.md'))

    total_saved = 0

    print("\n" + "="*70)
    print("FINAL CONDENSING PASS - Targeting 10 more pages")
    print("="*70 + "\n")

    for filename in chapter_files:
        saved = final_condense(filename)
        if saved > 0:
            print(f"{filename}: saved {saved} lines")
            total_saved += saved

    print("\n" + "="*70)
    print(f"Total lines saved: {total_saved}")
    print(f"Estimated pages saved: {total_saved // 25}")
    print("="*70 + "\n")

if __name__ == "__main__":
    main()
