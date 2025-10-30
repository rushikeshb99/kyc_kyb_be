"""
Small script to convert `documents.document_type` from an Enum-like column to VARCHAR(100).

Supported dialects: postgresql, mysql/mariadb.
For sqlite, altering column type in-place isn't supported reliably; see README and consider recreating the DB.

Usage:
    "D:/New folder/Codes/python/kyc/venv/Scripts/python.exe" scripts/convert_document_type_column.py

It will use the app's SQLALCHEMY_DATABASE_URI and run within the Flask app context.
"""
import sys
import os

# Ensure project root is importable
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.extensions import db

app = create_app()

with app.app_context():
    engine = db.get_engine()
    dialect = engine.dialect.name
    print(f"Detected dialect: {dialect}")

    if dialect == 'postgresql':
        sql = (
            "ALTER TABLE documents ALTER COLUMN document_type TYPE VARCHAR(100) USING document_type::varchar;"
        )
    elif dialect in ('mysql', 'mariadb'):
        sql = (
            "ALTER TABLE documents MODIFY document_type VARCHAR(100);"
        )
    elif dialect == 'sqlite':
        print("SQLite detected. ALTER COLUMN is limited on SQLite. Recommended approach: create a new table with desired schema, copy data, drop the old table, and rename the new one. Alternatively, recreate the DB.")
        sys.exit(1)
    else:
        print(f"Unsupported dialect: {dialect}")
        sys.exit(1)

    conn = engine.connect()
    trans = conn.begin()
    try:
        print('Running migration SQL:')
        print(sql)
        conn.execute(sql)
        trans.commit()
        print('Migration applied successfully.')
    except Exception as e:
        trans.rollback()
        print('Migration failed:', str(e))
        sys.exit(1)
