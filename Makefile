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
collectstatic: test
	uv run src/billy/manage.py collectstatic
runserver: test
	uv run src/billy/manage.py runserver
migrate: makemigrations
	uv run src/billy/manage.py migrate
makemigrations: test
	uv run src/billy/manage.py makemigrations
test: type
	uv run src/billy/manage.py test src/billy/*/tests --verbosity 3 --keepdb
seed:
	uv run src/billy/manage.py seed
restart: confirm
	@echo "This is destructive! You will be remaking your database!"
	$(RM) src/billy/*db.sqlite3
	uv run src/billy/manage.py migrate
	uv run src/billy/manage.py createsuperuser
confirm:
	@read -p "Is this okay? [y/N]: " ans; \
	case "$$ans" in \
		[yY]|[yY][eE][sS]) true ;; \
		*) echo "Aborted."; exit 1 ;; \
	esac

