# website/admin.py
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import current_user, login_required
from models.database import db, User, Subject, Chapter, Quiz, Question
import json
admin_bp = Blueprint('admin_bp', __name__)

def admin_required(func):
    """
    Optional decorator to ensure current_user is an admin.
    You can reuse this on each route.
    """
    from functools import wraps
    @wraps(func)
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('Unauthorized access!')
            return redirect(url_for('auth_bp.login'))
        return func(*args, **kwargs)
    return wrapper

@admin_bp.route('/dashboard', methods=['GET'])
@login_required
@admin_required
def dashboard():
    """
    Admin Dashboard:
    - Search bar for users, subjects, quizzes
    - Display summary chart (# of quizzes per subject)
    """
    search_query = request.args.get('search', '').strip()

    # --- Basic Searching ---
    # 1. Subjects (filter by name)
    subjects_query = Subject.query
    # 2. Users (filter by full_name or username, exclude admin role)
    users_query = User.query.filter(User.role != 'admin')
    # 3. Quizzes (optionally filter by ID or by chapter name)
    quizzes_query = Quiz.query

    if search_query:
        subjects_query = subjects_query.filter(Subject.name.ilike(f"%{search_query}%"))
        users_query = users_query.filter(
            (User.full_name.ilike(f"%{search_query}%")) | 
            (User.username.ilike(f"%{search_query}%"))
        )
        # For quizzes, we search by ID or the chapter name
        # (Join with Chapter so we can filter by Chapter.name)
        from sqlalchemy import or_
        from sqlalchemy.orm import joinedload
        quizzes_query = quizzes_query.join(Chapter).options(joinedload(Quiz.chapter)).filter(
            or_(
                Quiz.id.ilike(f"%{search_query}%"),
                Chapter.name.ilike(f"%{search_query}%")
            )
        )

    subjects = subjects_query.all()
    users = users_query.all()
    quizzes = quizzes_query.all()

    # --- Summary Chart Data (Quizzes per Subject) ---
    subject_labels = []
    quiz_counts = []
    for sub in Subject.query.all():
        # Count how many quizzes are under this subject via chapters
        total_quizzes = sum(len(chap.quizzes) for chap in sub.chapters)
        subject_labels.append(sub.name)
        quiz_counts.append(total_quizzes)

    return render_template(
        'admin_dashboard.html',
        subjects=subjects,
        users=users,
        quizzes=quizzes,
        search_query=search_query,
        subject_labels=json.dumps(subject_labels),
        quiz_counts=json.dumps(quiz_counts)
    )


# ----- Subject Management -----
@admin_bp.route('/subject/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_subject():
    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        new_subject = Subject(name=name, description=description)
        db.session.add(new_subject)
        db.session.commit()
        flash('Subject added successfully!')
        return redirect(url_for('admin_bp.dashboard'))
    return render_template('subject_form.html')

@admin_bp.route('/subject/edit/<int:subject_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_subject(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    if request.method == 'POST':
        subject.name = request.form['name']
        subject.description = request.form['description']
        db.session.commit()
        flash('Subject updated successfully!')
        return redirect(url_for('admin_bp.dashboard'))
    return render_template('subject_form.html', subject=subject)

@admin_bp.route('/subject/delete/<int:subject_id>', methods=['POST'])
@login_required
@admin_required
def delete_subject(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    if subject.chapters:
        flash("Move or delete all chapters before deleting this subject.")
        return redirect(url_for('admin_bp.dashboard'))
    db.session.delete(subject)
    db.session.commit()
    flash('Subject deleted successfully!')
    return redirect(url_for('admin_bp.dashboard'))

# ----- Chapter Management -----
@admin_bp.route('/chapter/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_chapter():
    subjects = Subject.query.all()
    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        subject_id = request.form['subject_id']
        new_chapter = Chapter(name=name, description=description, subject_id=subject_id)
        db.session.add(new_chapter)
        db.session.commit()
        flash('Chapter added successfully!')
        return redirect(url_for('admin_bp.dashboard'))
    return render_template('chapter_form.html', subjects=subjects)

# ----- Quiz Management -----
@admin_bp.route('/quiz/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_quiz():
    chapters = Chapter.query.all()
    if request.method == 'POST':
        chapter_id = request.form['chapter_id']
        time_duration = request.form['time_duration']
        remarks = request.form.get('remarks', '')
        new_quiz = Quiz(chapter_id=chapter_id, time_duration=time_duration, remarks=remarks)
        db.session.add(new_quiz)
        db.session.commit()
        flash('Quiz added successfully!')
        return redirect(url_for('admin_bp.dashboard'))
    return render_template('quiz_form.html', chapters=chapters)

# ----- Question Management -----
@admin_bp.route('/question/add/<int:quiz_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def add_question(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    if request.method == 'POST':
        question_statement = request.form['question_statement']
        option1 = request.form['option1']
        option2 = request.form['option2']
        option3 = request.form['option3']
        option4 = request.form['option4']
        correct_option = int(request.form['correct_option'])
        new_question = Question(
            quiz_id=quiz_id,
            question_statement=question_statement,
            option1=option1,
            option2=option2,
            option3=option3,
            option4=option4,
            correct_option=correct_option
        )
        db.session.add(new_question)
        db.session.commit()
        flash('Question added successfully!')
        return redirect(url_for('admin_bp.dashboard'))
    return render_template('question_form.html', quiz=quiz)

@admin_bp.route('/user/delete/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def delete_user(user_id):
    """Deletes a non-admin user from the database."""
    user_to_delete = User.query.get_or_404(user_id)
    # Optional: If you want to block deleting admin accounts:
    if user_to_delete.role == 'admin':
        flash('Cannot delete an admin user!')
        return redirect(url_for('admin_bp.dashboard'))
    
    db.session.delete(user_to_delete)
    db.session.commit()
    flash('User deleted successfully!')
    return redirect(url_for('admin_bp.dashboard'))