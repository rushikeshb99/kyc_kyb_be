from datetime import datetime, timezone
import uuid
from app.extensions import db

class BaseModel(db.Model):
    """
    Common fields that every table should have
    Like a template that all other tables copy
    """
    __abstract__ = True  # This won't create its own table

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))

    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),  # auto fill on insert
        nullable=False
    )

    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

def create_tables():
    """
    Create all database tables, Run this once to setup your database
    """
    db.create_all()