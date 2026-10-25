from flask_wtf import FlaskForm
from wtforms import StringField, EmailField, PasswordField, SubmitField
from wtforms.fields.numeric import IntegerField
from wtforms.validators import InputRequired, Length, ValidationError, Email
from sqlalchemy import select
from database.database import SessionLocal
from database.models import User_Authentication


class RegisterForm(FlaskForm):
    first_name = StringField(validators=[InputRequired(), Length(max=50)])
    last_name = StringField(validators=[InputRequired(), Length(max=50)])
    gender = StringField(validators=[InputRequired(), Length(max=50)])
    age = IntegerField(validators=[InputRequired()])
    weight = IntegerField(validators=[InputRequired()])
    height = IntegerField(validators=[InputRequired()])
    email = EmailField(validators=[InputRequired(), Email(), Length(max=100),])
    password = PasswordField(validators=[InputRequired(), Length(max=200)])

    submit = SubmitField('Sign Up')

    def validate_email(self, email):
        session = SessionLocal()

        try:
            statement = select(User_Authentication).where(
                User_Authentication.email == email.data
            )

            existing_email = session.scalar(statement)

            if existing_email:
                raise ValidationError(
                    'This email is already registered. '
                    'Please use another email address.'
                )

        finally:
            session.close()