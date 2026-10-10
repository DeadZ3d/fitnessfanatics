from flask_wtf import FlaskForm
from sqlalchemy.testing.pickleable import User
from wtforms import StringField, EmailField, PasswordField, SubmitField
from wtforms.validators import InputRequired, Length, ValidationError


class RegisterForm(FlaskForm):
    first_name = StringField(validators=[InputRequired(),Length(min=3,max=15)], render_kw={"placeholder": "First Name"})
    last_name = StringField(validators=[InputRequired(), Length(min=4, max=25)], render_kw={"placeholder": "Last Name"})
    gender = StringField(validators=[InputRequired(),Length(min=4,max=6)], render_kw={"placeholder": "Gender"})
    age = StringField(validators=[InputRequired()], render_kw={"placeholder": "Age"})
    weight = StringField(validators=[InputRequired()], render_kw={"placeholder": "Weight"})
    height = StringField(validators=[InputRequired()], render_kw={"placeholder": "Height"})
    email = EmailField(validators=[InputRequired(), Length(min=14, max=50)], render_kw={"placeholder": "Email Address"})
    password = PasswordField(validators=[InputRequired(),Length(min=10,max=30)], render_kw={"placeholder": "Password"})

    submit = SubmitField('Sign Up')

    def validate_email(self, email):
       existing_email = User.query.filter_by(
           email=email.data).first()
       if existing_email:
           raise (ValidationError('Username already exists.Please choose another username.'))