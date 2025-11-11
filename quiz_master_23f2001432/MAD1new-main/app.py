# app.py
from flask import Flask
from models.database import db, User
from website.auth import auth_bp
from website.admin import admin_bp
from website.user import user_bp
from flask_login import LoginManager
from werkzeug.security import generate_password_hash
from flask_migrate import Migrate
from sqlalchemy import text  # <-- Import text

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'mysecretkey'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///quiz_master.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Initialize the database with the Flask app
    db.init_app(app)
    migrate = Migrate(app, db)

    # Setup Flask-Login
    login_manager = LoginManager()
    login_manager.login_view = 'auth_bp.login'
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Register your blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(user_bp, url_prefix='/user')

    # Create tables (if not already present) and ensure there's an admin
    with app.app_context():
        db.create_all()
        # If no admin in DB, create one
        admin_user = User.query.filter_by(role='admin').first()
        if not admin_user:
            admin_user = User(
                username='admin@example.com',
                password=generate_password_hash('admin123'),
                full_name='Admin User',
                role='admin'
            )
            # Explicitly mark this as a textual SQL statement
            db.session.execute(text("PRAGMA foreign_keys=ON;"))
            db.session.add(admin_user)
            db.session.commit()

    return app

if __name__ == '__main__':
    application = create_app()
    application.run(debug=True, port=8080)
