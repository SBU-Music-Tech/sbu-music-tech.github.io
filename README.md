[sbumt.com](https://sbumt.com)

manage student projects from the repository root:

- `make add` — create a project page and add it to the showcase
- `make edit` — select a project and edit its showcase entry or page
- `make delete` — archive a project and remove it from the showcase
- `make restore` — restore an archived project and add it back to the showcase
- `make status` — list the current student projects
- `make help` — show the available commands

archived pages and a copy of the showcase image are stored in `archive/`. original images are kept in place because they may be shared. python 3 and make are required

each project has `about-project.txt` and `about-creator.txt` files in its `projects/<page-name>/` folder. after editing them, run `make sync` to update the pages. use `make edit` to show or hide the text; syncing preserves that setting.
