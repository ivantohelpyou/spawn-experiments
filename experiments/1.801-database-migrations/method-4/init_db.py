"""
Initialize the database with the base schema.
This creates the initial tables before running migrations.
"""
from sqlalchemy import create_engine
from models import Base

# Create engine
engine = create_engine("sqlite:///blog.db", echo=False)

# Create all tables
Base.metadata.create_all(engine)

print("Database initialized with base schema!")
