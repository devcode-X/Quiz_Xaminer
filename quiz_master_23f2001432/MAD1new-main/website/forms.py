# forms/auth_forms.py
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, DateField, RadioField
from wtforms.validators import DataRequired, Email, Length

class CombinedLoginForm(FlaskForm):
    username = StringField(
        'Email',
        validators=[DataRequired(), Email(message="Enter a valid email address.")]
    )
    password = PasswordField(
        'Password',
        validators=[DataRequired(), Length(min=6, message="Password must be at least 6 characters.")]
    )
    role = RadioField(
        'Login as',
        choices=[('admin', 'Admin'), ('user', 'User')],
        default='user',
        validators=[DataRequired()]
    )
    submit = SubmitField('Login')

class RegistrationForm(FlaskForm):
    username = StringField(
        'Email',
        validators=[DataRequired(), Email(), Length(max=100)]
    )
    password = PasswordField(
        'Password',
        validators=[DataRequired(), Length(min=6)]
    )
    full_name = StringField('Full Name', validators=[DataRequired(), Length(max=100)])
    qualification = StringField('Qualification', validators=[DataRequired(), Length(max=100)])
    dob = DateField('Date of Birth', format='%Y-%m-%d', validators=[DataRequired()])
    submit = SubmitField('Register')
