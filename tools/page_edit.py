#!/usr/bin/env python3
"""Edit project page descriptions and show or hide page text."""
import html
import re
from urllib.parse import quote
from project_helpers import PAGE, ROOT, choose, projects

TEXT_FILES = {'about the project': 'about-project.txt', 'about the creator': 'about-creator.txt'}


def section_pattern(name):
    return re.compile(r'(<section)(\s+hidden)?(>\s*<h2>' + re.escape(name) + r'</h2>\s*(?:<img class="creator-photo"[^>]*>\s*)?<p>)(.*?)(</p>\s*</section>)', re.DOTALL)


def edit_creator_photo(content):
    match = section(content, 'about the creator')
    print('1. Add or replace photo\n2. Remove photo')
    choice = input('> ').strip()
    if choice == '1':
        image = input('Image path (relative to repository root): ').strip()
        alt = input('Photo description (optional): ').strip()
        path = (ROOT / image).resolve()
        if not image or not path.is_relative_to(ROOT) or not path.is_file():
            raise ValueError('Provide an existing image inside the repository.')
        source = quote(path.relative_to(ROOT).as_posix(), safe='/')
        photo = f'<img class="creator-photo" src="../../{html.escape(source, quote=True)}" alt="{html.escape(alt, quote=True)}">'
    elif choice == '2':
        photo = ''
    else:
        print('Choose 1 or 2.')
        return content
    opening = match.group(3)
    opening = re.sub(r'<img class="creator-photo"[^>]*>\s*', '', opening)
    opening = opening.replace('<p>', (photo + '<p>') if photo else '<p>', 1)
    return content[:match.start(3)] + opening + content[match.end(3):]


def section(content, name):
    matches = list(section_pattern(name).finditer(content))
    if len(matches) != 1:
        raise ValueError(f'Could not uniquely find the "{name}" section. No changes were saved.')
    return matches[0]


def edit_text(content, name):
    match = section(content, name)
    old = html.unescape(match.group(4))
    print(f'Current text: {old or "(empty)"}')
    value = input('New text (leave empty to keep current text): ').strip()
    if not value:
        return content
    return content[:match.start(4)] + html.escape(value) + content[match.end(4):]


def edit_project_link(content):
    matches = list(re.finditer(r'<p><a href="([^"]*)">view the project ↗</a></p>', content))
    if len(matches) > 1:
        raise ValueError('Could not uniquely find the project link.')
    current = html.unescape(matches[0].group(1)) if matches else ''
    value = input(f'External project URL [{current or "none"}]: ').strip()
    if not value:
        return content
    if not value.startswith(('https://', 'http://')):
        raise ValueError('External URL must start with https:// or http://.')
    link = f'<p><a href="{html.escape(value, quote=True)}">view the project ↗</a></p>'
    if matches:
        match = matches[0]
        return content[:match.start()] + link + content[match.end():]
    match = section(content, 'about the project')
    return content[:match.start()] + link + '\n  ' + content[match.start():]


def visibility(content, visible):
    # Validate the complete expected structure before changing anything.
    for name in ('about the project', 'about the creator'):
        section(content, name)
    headings = list(re.finditer(r'<h1(?:\s+hidden)?>(.*?)</h1>', content, re.DOTALL))
    if len(headings) != 1:
        raise ValueError('Could not uniquely find the project heading. No changes were saved.')
    content = re.sub(r'<h1(?:\s+hidden)?>(.*?)</h1>', lambda m: '<h1>' + m.group(1) + '</h1>', content, count=1, flags=re.DOTALL)
    for name in ('about the project', 'about the creator'):
        content = section_pattern(name).sub(lambda m: m.group(1) + ('' if visible else ' hidden') + m.group(3) + m.group(4) + m.group(5), content, count=1)
    return content


def apply_text_files(content, folder):
    for name, filename in TEXT_FILES.items():
        match = section(content, name)
        text = (folder / filename).read_text(encoding='utf-8').rstrip('\n')
        content = content[:match.start(4)] + html.escape(text) + content[match.end(4):]
    return content


def main(project=None):
    if project is None:
        _, project = choose(projects(PAGE.read_text(encoding='utf-8')))
    url = project['url']
    if not re.fullmatch(r'projects/[a-z0-9]+(?:-[a-z0-9]+)*/', url):
        raise ValueError('This project does not link to a valid project page.')
    page = ROOT / url / 'index.html'
    content = apply_text_files(page.read_text(encoding='utf-8'), page.parent)
    section(content, 'about the project')
    section(content, 'about the creator')
    while True:
        print('\n1. Edit about the project\n2. Edit about the creator\n3. Creator photo\n4. Show page text\n5. Hide page text (unfinished page)\n6. Save\n7. Creator name\n8. Project link')
        choice = input('> ').strip()
        if choice == '1':
            content = edit_text(content, 'about the project')
        elif choice == '2':
            content = edit_text(content, 'about the creator')
        elif choice == '3':
            content = edit_creator_photo(content)
        elif choice == '4':
            content = visibility(content, True)
            print('Page text will be visible.')
        elif choice == '5':
            content = visibility(content, False)
            print('Descriptions will be hidden; the title and creator name remain.')
        elif choice == '6':
            for name, filename in TEXT_FILES.items():
                text = html.unescape(section(content, name).group(4))
                (page.parent / filename).write_text(text + ('\n' if text else ''), encoding='utf-8')
            page.write_text(content, encoding='utf-8')
            print(f'Saved {url}index.html.')
            return
        elif choice == '7':
            names = list(re.finditer(r'<p class="creator-name">(.*?)</p>', content, re.DOTALL))
            if len(names) != 1:
                raise ValueError('Could not uniquely find the creator name.')
            value = input(f'Creator name [{html.unescape(names[0].group(1))}]: ').strip()
            if value:
                content = content[:names[0].start(1)] + html.escape(value) + content[names[0].end(1):]
        elif choice == '8':
            content = edit_project_link(content)
        else:
            print('Choose a number from 1 to 8.')


if __name__ == '__main__':
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        pass
    except (ValueError, OSError) as exc:
        raise SystemExit(str(exc))
