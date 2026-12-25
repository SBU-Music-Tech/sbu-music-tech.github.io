[sbumt.com](https://sbumt.com)

manage student projects from the repository root:

- `make add` — create a project page and add it to the showcase
- `make add-additional` — enter a title and folder name to create an empty Additional page with a back button and add its link to Additional; press Enter to use the suggested folder name (for example, `speaker_system`). If the folder name exactly matches an archive in `archive/additional/`, the entire page is restored instead, preserving its HTML and other files. The entered title is used for the directory link. Edit the page directly in `additional/<folder>/index.html`.
- `make delete-additional` — select an Additional page and confirm to move its entire folder into `archive/additional/<folder>/` and remove its link. Restore it with `make add-additional` using the exact same folder name.
- `make edit` — select a project and edit its showcase entry or page
- `make delete` — archive a project and remove it from the showcase
- `make restore` — restore an archived project and add it back to the showcase
- `make status` — list current student projects, active Additional pages, and archived Additional pages with their folder paths
- `make help` — show the available commands

archived pages and a copy of the showcase image are stored in `archive/`. original images are kept in place because they may be shared. python 3 and make are required

each project has `about-project.txt` and `about-creator.txt` files in its `projects/<page-name>/` folder. after editing them, run `make sync` to update the pages. use `make edit` to show or hide the text; syncing preserves that setting
