from flask import Blueprint, redirect, render_template, url_for
from flask_login import current_user, login_required
from functions.meal_plan_generator.meal_plan_service import get_week_plan
from blueprints.goals.goal_selection_setup import get_goal_selection_data
from blueprints.goals.routes import get_goals
from datetime import date


home_bp = Blueprint('home', __name__)

today = date.today()

@home_bp.route('/about')
def about():
    return render_template('base/about.html')
@home_bp.route('/')
@login_required
def home():
    today = date.today()

    meal_plan, meal_api_error, _ = get_week_plan(
        current_user,
        get_goals(),
        today=today
    )

    today_meals = (
        meal_plan["days"][today.weekday()]
        if meal_plan else None
    )

    user_id = int(current_user.get_id())
    goal = get_goal_selection_data(user_id)

    if goal is None:
        return redirect(url_for('goals.setup_questionnaire'))

    return render_template(
    'base/home.html',
    today=today,
    today_meals=today_meals,
    meal_api_error=meal_api_error,
    goals=get_goals(),
    goal=goal
)
