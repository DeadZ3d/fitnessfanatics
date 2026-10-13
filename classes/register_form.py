from flask_wtf import FlaskForm
from wtforms import StringField, EmailField, PasswordField, SubmitField
from wtforms.fields.numeric import IntegerField
from wtforms.validators import InputRequired, Length, ValidationError
from classes.database_classes import AuthenticationTable

# Form when user is trying to register his account.


class RegisterForm(FlaskForm):
    first_name = StringField(validators=[InputRequired(),Length(min=3,max=15)])
    last_name = StringField(validators=[InputRequired(), Length(min=4, max=25)])
    gender = StringField(validators=[InputRequired(),Length(min=4,max=6)])
    age = IntegerField(validators=[InputRequired()])
    weight = IntegerField(validators=[InputRequired()])
    height = IntegerField(validators=[InputRequired()])
    email = EmailField(validators=[InputRequired(), Length(max=70)])
    password = PasswordField(validators=[InputRequired(),Length(min=10,max=30)])

    submit = SubmitField('Sign Up')

    # Checking if the email is already associated with another account.

    def validate_email(self, email):
       existing_email = AuthenticationTable.query.filter_by(
           user_email=email.data).first()
       if existing_email:
           raise (ValidationError('Username already exists.Please choose another username.'))