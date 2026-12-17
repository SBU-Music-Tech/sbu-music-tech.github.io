#!/usr/bin/env python3
"""List the projects currently in the student showcase."""
from project_helpers import PAGE, projects

try:
    items = projects(PAGE.read_text(encoding='utf-8'))
    if items:
        for number, (_, project) in enumerate(items, 1):
            print(f"{number}. {project['title']}")
    else:
        print('No projects in the showcase.')
except (OSError, ValueError) as exc:
    raise SystemExit(str(exc))
