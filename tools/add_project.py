#!/usr/bin/env python3
"""Create a project page and add it to the homepage showcase."""
import html
import re
import shutil
import os
import tempfile
from urllib.parse import quote
from project_helpers import ROOT, PAGE, entry


def main():
    title = input('Project title: ').strip()
    creator = input('Creator name: ').strip()
    slug = input('Page name (lowercase letters, numbers, hyphens): ').strip()
    image = input('Image path (relative to repository root): ').strip()
    alt = input('Image description: ').strip()
    external = input('External project URL: ').strip()
    if not all((title, creator, slug, image, alt, external)):
        raise ValueError('All fields are required.')
    if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', slug):
        raise ValueError('Page name must use lowercase letters, numbers and single hyphens.')
    if not external.startswith(('https://', 'http://')):
        raise ValueError('External URL must start with https:// or http://.')
    image_path = (ROOT / image).resolve()
    if not image_path.is_relative_to(ROOT) or not image_path.is_file():
        raise ValueError('Image must be an existing file inside the repository.')
    image = image_path.relative_to(ROOT).as_posix()
    folder = ROOT / 'projects' / slug
    if folder.exists():
        raise ValueError('A project with that page name already exists.')
    content = PAGE.read_text(encoding='utf-8')
    start = content.find('<div class="covers">')
    end = content.find('        </div>', start)
    if start < 0 or end < 0:
        raise ValueError('Could not find the project showcase in index.html.')
    safe = lambda text: html.escape(text, quote=True)
    link = f'  <p><a href="{safe(external)}">view the project ↗</a></p>\n' if external else ''
    page = f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{safe(title)} — sbu music tech</title>
  <link rel="icon" href="../../images/favicon.png">
  <link rel="stylesheet" href="../project.css?v=4">
</head>
<body>
  <p><a href="../../">← home</a></p>
  <div class="project-heading">
    <h1>{safe(title)}</h1>
    <p class="creator-name">{safe(creator)}</p>
  </div>
  <img class="project-image" src="../../{safe(quote(image, safe='/'))}" alt="{safe(alt)}">
{link}  <section hidden><h2>about the project</h2><p></p></section>
  <section hidden><h2>about the creator</h2><p></p></section>
</body>
</html>
'''
    project = {'url': f'projects/{slug}/', 'title': title, 'image': quote(image, safe='/'), 'alt': alt}
    temporary = None
    created = False
    try:
        folder.mkdir(parents=True)
        created = True
        (folder / 'index.html').write_text(page, encoding='utf-8')
        (folder / 'about-project.txt').write_text('', encoding='utf-8')
        (folder / 'about-creator.txt').write_text('', encoding='utf-8')
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=ROOT, delete=False) as output:
            temporary = output.name
            output.write(content[:end] + entry(project) + content[end:])
        os.chmod(temporary, PAGE.stat().st_mode)
        os.replace(temporary, PAGE)
    except BaseException:
        if created:
            shutil.rmtree(folder, ignore_errors=True)
        if temporary and os.path.exists(temporary):
            os.unlink(temporary)
        raise
    print(f'Created projects/{slug}/ and added it to the showcase.')


if __name__ == '__main__':
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        pass
    except (ValueError, OSError) as exc:
        raise SystemExit(str(exc))
