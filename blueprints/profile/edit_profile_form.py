from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    SelectField,
    IntegerField,
    FloatField,
    SubmitField
)
from wtforms.validators import (
    InputRequired,
    DataRequired,
    Length,
    Email,
    NumberRange,
    ValidationError
)
from sqlalchemy import select

from database.database import SessionLocal
from database.models import User_Authentication


class EditProfileForm(FlaskForm):
    first_name = StringField(
        validators=[InputRequired(), Length(max=50)]
    )

    last_name = StringField(
        validators=[InputRequired(), Length(max=50)]
    )

    gender = SelectField(
        "Gender",
        choices=[
            ("", "Select gender"),
            ("Male", "Male"),
            ("Female", "Female")
        ],
        validators=[DataRequired()]
    )

    age = IntegerField(
        validators=[InputRequired(), NumberRange(min=1)]
    )

    weight = FloatField(
        validators=[InputRequired(), NumberRange(min=0.1)]
    )

    height = FloatField(
        validators=[InputRequired(), NumberRange(min=0.1)]
    )

    email = StringField(
        validators=[
            InputRequired(),
            Email(),
            Length(max=100)
        ]
    )

    submit = SubmitField('Save Changes')

    def __init__(self, user_id, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.user_id = user_id

    def validate_email(self, email):
        with SessionLocal() as session:
            existing_email = session.scalar(
                select(User_Authentication).where(
                    User_Authentication.email == email.data,
                    User_Authentication.user_id != self.user_id
                )
            )

            if existing_email:
                raise ValidationError(
                    'This email is already registered. '
                    'Please use another email address.'
                )