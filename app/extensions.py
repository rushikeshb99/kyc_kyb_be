from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

# create database connection object
db = SQLAlchemy()

# database migration tool
migrate = Migrate()