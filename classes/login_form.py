from flask_wtf import FlaskForm
from wtforms import EmailField, PasswordField, SubmitField
from wtforms.validators import InputRequired, Length, Email

class LoginForm(FlaskForm):
    email = EmailField(validators=[InputRequired(), Email(), Length(max=100),], render_kw={'placeholder': 'Email Address'},)
    password = PasswordField(validators=[InputRequired(), Length(min=10, max=200),], render_kw={'placeholder': 'Password'},)

    submit = SubmitField('Login')