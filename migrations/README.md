This folder contains migration helpers for changing the database schema.

Notes:

- The project uses Flask-Migrate (Alembic). If you haven't initialized migrations yet run:

  flask db init

  Then create a revision and upgrade:

  flask db migrate -m "describe change"
  flask db upgrade

- Because the repository's `migrations/` folder is currently minimal, a safe, standalone data-migration script is also provided at `scripts/convert_document_type_column.py` which handles Postgres and MySQL. SQLite requires manual steps (or recreating the DB) because ALTER COLUMN operations are limited.

- Always back up your database before running schema migrations or direct ALTER statements.
