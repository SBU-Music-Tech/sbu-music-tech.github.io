#!/usr/bin/env python3
"""Create or restore an Additional page and add its directory link."""
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    title = input('Page title: ').strip()
    if not title:
        raise ValueError('A page title is required.')
    default_slug = re.sub(r'[^a-z0-9]+', '_', title.lower()).strip('_')
    slug = input(f'Page folder [{default_slug}]: ').strip() or default_slug
    if not re.fullmatch(r'[a-z0-9]+(?:[_-][a-z0-9]+)*', slug):
        raise ValueError('Use lowercase letters, numbers, underscores or hyphens for the folder.')

    directory = ROOT / 'additional'
    index = directory / 'index.html'
    folder = directory / slug
    if folder.exists() or folder.is_symlink():
        raise ValueError(f'additional/{slug}/ already exists.')
    content = index.read_text(encoding='utf-8')
    nav = re.search(r'<nav\b[^>]*aria-label="Additional projects"[^>]*>.*?</nav>', content, re.DOTALL)
    if not nav:
        raise ValueError('Could not find the Additional projects navigation.')
    url = f'/additional/{slug}/'
    if re.search(r'href=[\'\"]' + re.escape(url) + r'[\'\"]', content):
        raise ValueError('A link to that page already exists.')
    end = content.rfind('  </nav>', nav.start(), nav.end())
    if end < 0:
        end = nav.end() - len('</nav>')
    safe_title = html.escape(title, quote=True)
    link = f'    <a href="{url}">{safe_title}</a>\n'
    archive = ROOT / 'archive' / 'additional' / slug
    if archive.exists() or archive.is_symlink():
        if archive.is_symlink() or not archive.is_dir() or not (archive / 'index.html').is_file():
            raise ValueError(f'Invalid archived page at archive/additional/{slug}/.')
        archive.rename(folder)
        try:
            index.write_text(content[:end] + link + content[end:], encoding='utf-8')
        except BaseException:
            folder.rename(archive)
            raise
        print(f'Restored additional/{slug}/ from its archive and linked it from Additional.')
        return
    page = f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{safe_title} — sbu music tech</title>
  <link rel="icon" type="image/png" href="/images/favicon.png">
  <style>
    body {{ margin: 1.5rem; color: #222; background: #fff; font: 16px/1.4 Georgia, serif; }}
    img {{ display: block; max-width: 100%; height: auto; }}
    main {{ max-width: 746px; }}
    .heading-row {{ display: flex; align-items: baseline; flex-wrap: wrap; gap: 1rem; margin: 1rem 0; }}
    h1 {{ margin: 0; font-size: 1rem; font-weight: normal; }}
  </style>
</head>
<body>
  <p><a href="/additional/">← back</a></p>
  <main>
  </main>
</body>
</html>
'''
    folder.mkdir()
    try:
        (folder / 'index.html').write_text(page, encoding='utf-8')
        index.write_text(content[:end] + link + content[end:], encoding='utf-8')
    except BaseException:
        (folder / 'index.html').unlink(missing_ok=True)
        folder.rmdir()
        raise
    print(f'Created additional/{slug}/index.html and linked it from Additional.')


if __name__ == '__main__':
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        pass
    except (ValueError, OSError) as exc:
        raise SystemExit(str(exc))
