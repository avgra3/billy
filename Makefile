.ONESHELL:
.PHONY: lint check test
lint:
	uv run --dev ruff format
check: lint
	uv run --dev ruff check --select I --fix
	uv run --dev ruff format
type: check
	uv run --dev ty check

# Django Specific stuff
runserver: type
	uv run src/billy/manage.py runserver
migrate: makemigrations
	uv run src/billy/manage.py migrate
makemigrations:
	uv run src/billy/manage.py makemigrations
test: type
	uv run src/billy/manage.py test src/billy/*/tests --verbosity 3 --keepdb

