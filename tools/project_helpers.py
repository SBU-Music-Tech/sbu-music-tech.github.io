"""Helpers for the student project management tools."""
import html
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote, unquote

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / 'index.html'
ENTRY = re.compile(r'^[ \t]*<a\b[^>]*>\s*<img\b[^>]*>\s*</a>[ \t]*\n?', re.MULTILINE)


class Attributes(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags = {}

    def handle_starttag(self, tag, attrs):
        self.tags[tag] = dict(attrs)


def projects(content):
    start = content.find('<div class="covers">')
    end = content.find('        </div>', start)
    if start < 0 or end < 0:
        raise ValueError('Could not find the project showcase in index.html.')
    result = []
    for match in ENTRY.finditer(content, start, end):
        parser = Attributes()
        parser.feed(match.group())
        a, img = parser.tags.get('a', {}), parser.tags.get('img', {})
        if not all((a.get('href'), a.get('title'), img.get('src'), img.get('alt'))):
            raise ValueError('A project is missing a URL, title, image, or description.')
        result.append((match, {'url': a['href'], 'title': a['title'], 'image': img['src'], 'alt': img['alt']}))
    return result


def choose(items):
    if not items:
        raise ValueError('There are no projects to select.')
    for number, (_, project) in enumerate(items, 1):
        print(f"{number}. {project['title']} — {project['url']}")
    try:
        number = int(input('> '))
        if not 1 <= number <= len(items):
            raise ValueError
    except ValueError:
        raise ValueError('Enter a valid project number.') from None
    return items[number - 1]


def validate(project):
    if not all(project.values()):
        raise ValueError('All fields are required.')
    if not re.fullmatch(r'projects/[a-z0-9]+(?:-[a-z0-9]+)*/', project['url']):
        raise ValueError('Project URL must look like projects/project-name/.')
    if not (ROOT / project['url'] / 'index.html').is_file():
        raise ValueError('Project page does not exist.')
    path = (ROOT / unquote(project['image'])).resolve()
    if not path.is_relative_to(ROOT) or not path.is_file():
        raise ValueError('Image must be an existing file inside the repository.')
    project['image'] = quote(path.relative_to(ROOT).as_posix(), safe='/')


def entry(project):
    p = {key: html.escape(value, quote=True) for key, value in project.items()}
    return (f'          <a href="{p["url"]}" title="{p["title"]}">\n'
            f'            <img src="{p["image"]}" alt="{p["alt"]}">\n'
            '          </a>\n')
