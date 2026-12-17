#!/usr/bin/env python3
"""Select a project and edit its showcase entry or page."""
from project_helpers import PAGE, choose, entry, projects, validate
from page_edit import main as edit_page


def main():
    _, project = choose(projects(PAGE.read_text(encoding='utf-8')))
    while True:
        print('\n1. showcase\n2. page')
        choice = input('> ').strip()
        if choice == '1':
            updated = project.copy()
            print('Press Enter to keep the current value.')
            for key, label in [('title', 'Title'), ('image', 'Image path'), ('alt', 'Image description')]:
                value = input(f'{label} [{updated[key]}]: ').strip()
                if value:
                    updated[key] = value
            validate(updated)
            content = PAGE.read_text(encoding='utf-8')
            matches = [(m, p) for m, p in projects(content) if p['url'] == project['url']]
            if len(matches) != 1:
                raise ValueError('Could not uniquely find the project; no changes saved.')
            match = matches[0][0]
            PAGE.write_text(content[:match.start()] + entry(updated) + content[match.end():], encoding='utf-8')
            project = updated
            print('Showcase entry updated.')
        elif choice == '2':
            edit_page(project)
        else:
            print('Choose 1 or 2.')


if __name__ == '__main__':
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        pass
    except (ValueError, OSError) as exc:
        raise SystemExit(str(exc))
