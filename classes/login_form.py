from flask_wtf import FlaskForm
from wtforms import EmailField, PasswordField, SubmitField
from wtforms.validators import InputRequired, Length

# Form when user is trying to log in into his account.

class LoginForm(FlaskForm):
    email = EmailField(validators=[InputRequired(), Length(min=5, max=20)], render_kw={"placeholder": "Email Address"})
    password = PasswordField(validators=[InputRequired(),Length(min=10,max=30)], render_kw={"placeholder": "Password"})

    submit = SubmitField('Login')