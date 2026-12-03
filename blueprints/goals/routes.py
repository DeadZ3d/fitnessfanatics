from flask import Blueprint, render_template, session, redirect, url_for
from flask_login import login_required, current_user
from blueprints.goals.goal_selection_setup import get_goal_selection_data
from blueprints.goals.questionnare_form import QuestionnaireForm
from blueprints.workout.training_program_setup import create_training_setup
from functions.questionnaire_goals import planner_goals


goals_bp = Blueprint('goals', __name__)


def get_goals():
    # default answers if the user skipped the questions
    goals = {'goal': 'Maintenance', 'experience': 'Beginner', 'equipment': 'Dumbbells', 'minutes': 30}
    goals.update(session.get('goals', {}))
    return goals



# Makes the workout and meal pages use these questionnaire answers
# keep_existing leaves the choices alone if they were already set in this session
def remember_goals(goal_type, experience=None, minutes=None, keep_existing=False):
    if keep_existing and 'goals' in session:
        return
    session['goals'] = {**get_goals(), **planner_goals(goal_type, experience, minutes)}


@goals_bp.route('/goal_selection')
@login_required
def goal_selection():

    user_id = int(current_user.get_id())
    goal = get_goal_selection_data(user_id)

    if goal is None:
        return redirect(url_for('goals.setup_questionnaire'))

    return render_template('base/home.html', goal=goal)

# Getting the user's current goal
@goals_bp.route('/setup_questionnaire', methods=['GET', 'POST'])
@login_required
def setup_questionnaire():

    form = QuestionnaireForm()

    if form.validate_on_submit():

        user_id = int(current_user.get_id())

        create_training_setup(
            user_id=user_id,
            goal=form.goal.data,
            experience=form.experience.data,
            frequency=int(form.frequency.data),
            duration=form.duration.data,
            time_of_day=form.time_of_day.data,
            food_preferences=form.food_preferences.data
        )

        return redirect(url_for('home.home'))

    return render_template('account_setup/setup_questionnaire.html', form=form)