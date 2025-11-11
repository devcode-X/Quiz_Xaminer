# website/user.py
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import current_user, login_required
from models.database import db, Quiz, Score

user_bp = Blueprint('user_bp', __name__)

@user_bp.route('/dashboard')
@login_required
def dashboard():
    """
    Temporary route for backward compatibility.
    Redirects to quiz_portal.
    """
    return redirect(url_for('user_bp.quiz_portal'))

@user_bp.route('/quiz_portal')
@login_required
def quiz_portal():
    """Displays the quiz portal for normal users."""
    if current_user.role != 'user':
        flash('Unauthorized access!')
        return redirect(url_for('auth_bp.login'))
    quizzes = Quiz.query.all()
    user_scores = (
    Score.query
    .filter_by(user_id=current_user.id)
    .order_by(Score.time_stamp_of_attempt.desc())
    .limit(5)
    .all()
)
    return render_template('user_dashboard.html', quizzes=quizzes, scores=user_scores)

# @user_bp.route('/quiz/start/<int:quiz_id>', methods=['GET', 'POST'])
# @login_required
# def start_quiz(quiz_id):
#     """Allows a user to attempt a specific quiz."""
#     if current_user.role != 'user':
#         flash('Unauthorized access!')
#         return redirect(url_for('auth_bp.login'))
#     quiz = Quiz.query.get_or_404(quiz_id)
#     questions = quiz.questions
#     if request.method == 'POST':
#         score = 0
#         for question in questions:
#             selected_option = request.form.get(str(question.id))
#             if selected_option and int(selected_option) == question.correct_option:
#                 score += 1
#         new_score = Score(quiz_id=quiz_id, user_id=current_user.id, total_scored=score)
#         db.session.add(new_score)
#         db.session.commit()
#         flash(f'Quiz completed! You scored {score}.')
#         return redirect(url_for('user_bp.quiz_portal'))
#     return render_template('quiz_attempt.html', quiz=quiz, questions=questions)
@user_bp.route('/quiz/start/<int:quiz_id>', methods=['GET', 'POST'])
@login_required
def start_quiz(quiz_id):
    """Allows a user to attempt a specific quiz."""
    if current_user.role != 'user':
        flash('Unauthorized access!')
        return redirect(url_for('auth_bp.login'))
    
    quiz = Quiz.query.get_or_404(quiz_id)
    questions = quiz.questions

    if request.method == 'POST':
        # Calculate the user's score
        score = 0
        for question in questions:
            selected_option = request.form.get(str(question.id))
            if selected_option and int(selected_option) == question.correct_option:
                score += 1
        
        # Record the new score in the database
        new_score = Score(quiz_id=quiz_id, user_id=current_user.id, total_scored=score)
        db.session.add(new_score)
        db.session.commit()

        # Render the quiz_result.html template
        total_questions = len(questions)
        return render_template(
            'quiz_result.html',
            quiz=quiz,
            score=score,
            total_questions=total_questions
        )
    
    # If it's a GET request, display the quiz
    return render_template('quiz_attempt.html', quiz=quiz, questions=questions)