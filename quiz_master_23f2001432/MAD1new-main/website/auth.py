# website/auth.py
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models.database import db, User
from website.forms import CombinedLoginForm, RegistrationForm

auth_bp = Blueprint('auth_bp', __name__)

@auth_bp.route('/')
def home():
    return render_template('home.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Single login route for both admin and user, using a radio button to pick role."""
    if current_user.is_authenticated:
        # If already logged in, just redirect them properly
        if current_user.role == 'admin':
            return redirect(url_for('admin_bp.dashboard'))
        else:
            return redirect(url_for('user_bp.quiz_portal'))

    form = CombinedLoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and check_password_hash(user.password, form.password.data):
            # Check if DB role matches what the user selected
            if user.role != form.role.data:
                flash(f"You don't have {form.role.data} privileges.")
                return redirect(url_for('auth_bp.login'))
            # If roles match, log in
            login_user(user)
            flash('Login successful!')
            # Route to admin or user dashboard based on role
            if user.role == 'admin':
                return redirect(url_for('admin_bp.dashboard'))
            else:
                return redirect(url_for('user_bp.quiz_portal'))
        else:
            flash('Invalid username or password')
            return redirect(url_for('auth_bp.login'))
    return render_template('login.html', form=form)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """Registers a new user, unless they are already logged in."""
    if current_user.is_authenticated:
        # Redirect logged-in users to the appropriate page.
        if current_user.role == 'admin':
            return redirect(url_for('admin_bp.dashboard'))
        else:
            return redirect(url_for('user_bp.quiz_portal'))
    
    form = RegistrationForm()
    if form.validate_on_submit():
        existing_user = User.query.filter_by(username=form.username.data).first()
        if existing_user:
            flash('User already exists!')
            return redirect(url_for('auth_bp.register'))

        hashed_password = generate_password_hash(form.password.data)
        new_user = User(
            username=form.username.data,
            password=hashed_password,
            full_name=form.full_name.data,
            qualification=form.qualification.data,
            dob=form.dob.data,
            role='user'
        )
        db.session.add(new_user)
        db.session.commit()
        flash('Registration successful! Please log in.')
        return redirect(url_for('auth_bp.login'))

    return render_template('register.html', form=form)

@auth_bp.route('/logout')
def logout():
    """Logs out the current user."""
    logout_user()
    flash('You have been logged out')
    return redirect(url_for('auth_bp.login'))
