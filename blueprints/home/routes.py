from flask import Blueprint, redirect, render_template, url_for
from flask_login import current_user, login_required

from blueprints.goals.goal_selection_setup import get_goal_selection_data
from blueprints.goals.routes import get_goals

home_bp = Blueprint('home', __name__)



@home_bp.route('/about')
def about():
    return render_template('base/about.html')
@home_bp.route('/')
@login_required
def home():

    user_id = int(current_user.get_id())
    goal = get_goal_selection_data(user_id)

    if goal is None:
        return redirect(url_for('goals.setup_questionnaire'))

    return render_template(
        'base/home.html', goals=get_goals(), goal=goal)
