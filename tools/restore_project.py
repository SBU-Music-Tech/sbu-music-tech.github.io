#!/usr/bin/env python3
"""Restore an archived project to the showcase."""
import json
import re
import shutil
from urllib.parse import unquote
from project_helpers import ROOT, PAGE, choose, entry, projects


def main():
    archive_root = ROOT / 'archive'
    items = []
    for folder in sorted(archive_root.iterdir()) if archive_root.exists() else []:
        metadata = folder / 'project.json'
        if folder.is_dir() and metadata.is_file():
            project = json.loads(metadata.read_text(encoding='utf-8'))
            items.append((folder, project))
    folder, project = choose(items)
    url = project.get('url', '')
    if not re.fullmatch(r'projects/[a-z0-9]+(?:-[a-z0-9]+)*/', url) or folder.name != url.split('/')[1]:
        raise ValueError('Invalid archived project path.')
    target = ROOT / url
    if target.exists():
        raise ValueError('A project page already exists at that path; nothing was restored.')
    image = (ROOT / unquote(project['image'])).resolve()
    if not image.is_relative_to(ROOT) or image == ROOT:
        raise ValueError('Invalid archived image path.')
    if not (folder / 'page' / 'index.html').is_file() or not (folder / 'showcase-image').is_file():
        raise ValueError('The archive is incomplete.')
    content = PAGE.read_text(encoding='utf-8')
    if any(p['url'] == url for _, p in projects(content)):
        raise ValueError('This project is already in the showcase.')
    start = content.find('<div class="covers">')
    end = content.find('        </div>', start)
    if start < 0 or end < 0:
        raise ValueError('Could not find the project showcase.')
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(folder / 'page', target)
    if not image.exists():
        image.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(folder / 'showcase-image', image)
    PAGE.write_text(content[:end] + entry(project) + content[end:], encoding='utf-8')
    shutil.rmtree(folder)
    print(f"Restored '{project['title']}' to the showcase.")


if __name__ == '__main__':
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        pass
    except (ValueError, OSError, KeyError) as exc:
        raise SystemExit(str(exc))
