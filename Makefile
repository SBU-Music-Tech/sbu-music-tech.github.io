.PHONY: add add-additional delete-additional edit delete status restore help sync

help:
	@printf '%s\n' 'project management commands:' \
	  '  make add      create a project page and add it to the showcase' \
	  '  make add-additional  create or restore a page and link it from Additional' \
	  '  make delete-additional  archive an Additional page and remove its link' \
	  '  make edit     edit a project’s showcase entry or page' \
	  '  make delete   archive a project and remove it from the showcase' \
	  '  make restore  restore an archived project to the showcase' \
	  '  make status   list projects and active or archived Additional pages' \
	  '  make sync     apply edits from project description text files' \
		'  make view     view the project locally'\
	  '  make help     show this help' \
	  '' 'run commands from the repository root. python 3 and make are required'

restore:
	python3 tools/restore_project.py

sync:
	python3 tools/sync_projects.py

status:
	@python3 tools/list_projects.py

add:
	python3 tools/add_project.py

add-additional:
	python3 tools/add_additional.py

delete-additional:
	python3 tools/delete_additional.py

edit:
	python3 tools/edit_project.py

delete:
	python3 tools/delete_project.py

view:
	open http://127.0.0.1:8000 ; python3 -m http.server 8000 --bind 127.0.0.1
