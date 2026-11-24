from flask_wtf import FlaskForm
from wtforms import SubmitField
from wtforms.fields.choices import RadioField
from wtforms.validators import DataRequired


class QuestionnaireForm(FlaskForm):

    goal = RadioField(
        'Goal',
              choices=[
                  ('Losing Weight', 'Lose weight'),
                  ('Muscle Gain', 'Build muscle'),
                  ('Maintaining', 'Overall health')
              ],
              validators=[DataRequired()])

    experience = RadioField(
        'Experience',
         choices=[
             ('Beginner', 'Beginner'),
             ('Intermediate', 'Intermediate'),
             ('Advanced', 'Advanced')
         ],
            validators=[DataRequired()])

    frequency = RadioField(
        'Frequency',
         choices=[
             ('2', '2'),
             ('3', '3'),
             ('4', '4'),
             ('5', '5')],
         validators=[DataRequired()]
    )

    duration =  RadioField(
        'Duration',
         choices=[
             ('20', '20 minutes'),
             ('25', '25 minutes'),
             ('30', '30 minutes'),
             (45, '45 minutes')],
         validators=[DataRequired()]
    )

    time_of_day =  RadioField(
        'Time Of Day',
         choices=[
             ('morning', 'Morning'),
             ('midday', 'Midday'),
             ('evening', 'Evening')],
         validators=[DataRequired()]
    )


    food_preferences = RadioField(
        'Food Preferences',
        choices=[
            ('none', 'None'),
            ('vegetarian', 'Vegetarian'),
            ('vegan', 'Vegan'),
            ('dairy_free', 'Dairy Free'),
            ('gluten_free', 'Gluten Free'),
            ('no_pork', 'No Pork'),
            ('nut_allergy', 'Nut allergy')
        ])

    submit = SubmitField('Continue')