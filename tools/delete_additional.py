#!/usr/bin/env python3
"""Archive a selected Additional page and remove its directory link."""
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    directory = ROOT / 'additional'
    index = directory / 'index.html'
    content = index.read_text(encoding='utf-8')
    nav = re.search(r'<nav\b[^>]*aria-label="Additional projects"[^>]*>.*?</nav>', content, re.DOTALL)
    if not nav:
        raise ValueError('Could not find the Additional projects navigation.')
    pattern = re.compile(
        r'<a\s+href="/additional/([a-z0-9]+(?:[_-][a-z0-9]+)*)/"[^>]*>(.*?)</a>',
        re.DOTALL,
    )
    pages = list(pattern.finditer(content, nav.start(), nav.end()))
    if not pages:
        print('There are no Additional pages to archive.')
        return
    titles = [html.unescape(re.sub(r'<[^>]*>', '', match[2])).strip() for match in pages]
    for number, (match, title) in enumerate(zip(pages, titles), 1):
        print(f'{number}. {title} — /additional/{match[1]}/')
    try:
        choice = int(input('Page number: '))
        if not 1 <= choice <= len(pages):
            raise ValueError
    except ValueError:
        raise ValueError('Enter a valid page number.') from None
    match = pages[choice - 1]
    folder = directory / match[1]
    if folder.is_symlink() or folder.resolve().parent != directory.resolve():
        raise ValueError('Page folder must be directly inside additional/.')
    if not folder.is_dir():
        raise ValueError('The selected page folder is missing.')
    archive_directory = ROOT / 'archive' / 'additional'
    archive = archive_directory / match[1]
    if archive.exists() or archive.is_symlink():
        raise ValueError(f'An archive already exists at archive/additional/{match[1]}/.')
    title = titles[choice - 1]
    if input(f"Archive '{title}' in archive/additional/{match[1]}/? [y/N] ").strip().lower() not in ('y', 'yes'):
        print('Cancelled.')
        return

    # Remove all links to this page while preserving the rest of the directory.
    updated = content
    for link in reversed(pages):
        if link[1] == match[1]:
            start, end = link.span()
            line_start = content.rfind('\n', 0, start) + 1
            if not content[line_start:start].strip():
                start = line_start
                if content[end:end + 1] == '\n':
                    end += 1
            updated = updated[:start] + updated[end:]
    archive_directory.mkdir(parents=True, exist_ok=True)
    folder.rename(archive)
    try:
        index.write_text(updated, encoding='utf-8')
    except BaseException:
        archive.rename(folder)
        raise
    print(f'Archived page in archive/additional/{match[1]}/ and removed its link.')


if __name__ == '__main__':
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        pass
    except (ValueError, OSError) as exc:
        raise SystemExit(str(exc))
