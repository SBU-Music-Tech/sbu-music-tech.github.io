#!/usr/bin/env python3
"""Archive a project and remove it from the showcase."""
import json
import re
import shutil
from urllib.parse import unquote
from project_helpers import ROOT, PAGE, choose, projects


def main():
    content = PAGE.read_text(encoding='utf-8')
    match, project = choose(projects(content))
    if not re.fullmatch(r'projects/[a-z0-9]+(?:-[a-z0-9]+)*/', project['url']):
        raise ValueError('Invalid project page path.')
    slug = project['url'].split('/')[1]
    source = ROOT / 'projects' / slug
    archive = ROOT / 'archive' / slug
    image = (ROOT / unquote(project['image'])).resolve()
    if not (source / 'index.html').is_file() or not image.is_relative_to(ROOT) or not image.is_file():
        raise ValueError('The project page or showcase image is missing.')
    if archive.exists():
        raise ValueError('An archive with this project name already exists.')
    if input(f"Archive '{project['title']}'? [y/N] ").strip().lower() not in ('y', 'yes'):
        return
    archive.mkdir(parents=True)
    shutil.copytree(source, archive / 'page')
    shutil.copy2(image, archive / 'showcase-image')
    (archive / 'project.json').write_text(json.dumps(project, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    PAGE.write_text(content[:match.start()] + content[match.end():], encoding='utf-8')
    shutil.rmtree(source)
    print(f'Project archived in archive/{slug}/. Original image retained.')


if __name__ == '__main__':
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        pass
    except (ValueError, OSError) as exc:
        raise SystemExit(str(exc))
