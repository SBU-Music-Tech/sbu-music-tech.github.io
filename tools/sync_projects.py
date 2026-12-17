#!/usr/bin/env python3
"""Apply project description text files to the static HTML pages."""
from project_helpers import ROOT
from page_edit import apply_text_files


def main():
    updates = []
    for page in sorted((ROOT / 'projects').glob('*/index.html')):
        content = page.read_text(encoding='utf-8')
        updates.append((page, apply_text_files(content, page.parent)))
    for page, content in updates:
        page.write_text(content, encoding='utf-8')
    print(f'Synced {len(updates)} project page(s).')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError) as exc:
        raise SystemExit(str(exc))
