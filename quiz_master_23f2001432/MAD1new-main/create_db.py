# create_db.py
from app import create_app
from models.database import db

app = create_app()

with app.app_context():
    # Optional: Drop all tables (be cautious, this removes all data)
    db.drop_all()
    # Create all tables based on the current models
    db.create_all()
    print("Database schema updated successfully.")
