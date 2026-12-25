#!/usr/bin/env python3
"""List showcase projects and active or archived Additional pages."""
import html
import re
from project_helpers import ROOT, PAGE, projects

try:
    items = projects(PAGE.read_text(encoding='utf-8'))
    print('Student projects:')
    if items:
        for number, (_, project) in enumerate(items, 1):
            print(f"{number}. {project['title']}")
    else:
        print('No projects in the showcase.')

    print('\nAdditional pages (active):')
    directory = ROOT / 'additional'
    content = (directory / 'index.html').read_text(encoding='utf-8')
    nav = re.search(r'<nav\b[^>]*aria-label="Additional projects"[^>]*>.*?</nav>', content, re.DOTALL)
    if not nav:
        raise ValueError('Could not find the Additional projects navigation.')
    pages = list(re.finditer(
        r'<a\s+href="/additional/([a-z0-9]+(?:[_-][a-z0-9]+)*)/"[^>]*>(.*?)</a>',
        nav.group(), re.DOTALL,
    ))
    for number, match in enumerate(pages, 1):
        title = html.unescape(re.sub(r'<[^>]*>', '', match[2])).strip()
        status = '' if (directory / match[1] / 'index.html').is_file() else ' [page missing]'
        print(f'{number}. {title} — additional/{match[1]}/{status}')
    if not pages:
        print('No active Additional pages.')

    print('\nAdditional pages (archived):')
    archives = sorted((ROOT / 'archive' / 'additional').glob('*/index.html'))
    for number, page in enumerate(archives, 1):
        print(f'{number}. {page.parent.name} — archive/additional/{page.parent.name}/')
    if not archives:
        print('No archived Additional pages.')
except (OSError, ValueError) as exc:
    raise SystemExit(str(exc))
