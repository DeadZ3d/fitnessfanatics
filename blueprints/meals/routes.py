from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from blueprints.goals.routes import get_goals
from functions.meal_plan_generator.meal_plan_service import (
    get_week_plan,
    regenerate_week_plan,
)
from functions.meal_plan_generator.meal_planner import ProfileIncomplete
from functions.usda_api import UsdaApiError, fdc_url, search_foods
from functions.meal_history import get_meal_history

meals_bp = Blueprint('meals', __name__)

# This week's meal plan. It follows the goal and experience chosen in Profile & Goals.
@meals_bp.route('/meals')
@login_required
def meals():
    try:
        meal_plan, api_error, was_rebuilt = get_week_plan(current_user, get_goals())
    except ProfileIncomplete as exc:
        return render_template('profile/meals.html', plan=None, profile_error=str(exc))

    if was_rebuilt:
        flash("Your goals changed, so this week's meal plan was updated.", 'meal-info')
    if api_error:
        flash(f'{api_error} Foods marked "est." use approximate values.', 'meal-error')
    return render_template('profile/meals.html', plan=meal_plan, fdc_url=fdc_url)


# Replaces this week's meal plan with a new one
@meals_bp.route('/meals/regenerate', methods=['POST'])
@login_required
def regenerate_meals():
    try:
        _, api_error = regenerate_week_plan(current_user, get_goals())
    except ProfileIncomplete as exc:
        flash(str(exc), 'meal-error')
    else:
        flash("Here's a new plan for this week.", 'meal-success')
        if api_error:
            flash(f'{api_error} Foods marked "est." use approximate values.', 'meal-error')
    return redirect(url_for('meals.meals'))


# Looks up the nutrition of any food on USDA FoodData Central
@meals_bp.route('/meals/foods')
@login_required
def food_search():
    query = request.args.get('q', '').strip()
    results = []
    if query:
        try:
            results = search_foods(query, page_size=15)
        except UsdaApiError as exc:
            flash(str(exc), 'meal-error')
    return render_template('profile/food_search.html', query=query, results=results, fdc_url=fdc_url)


@meals_bp.route('/meal-history')
@login_required
def meal_history():

    history = get_meal_history(
        int(current_user.get_id())
    )

    return render_template('profile/meal_history.html', history=history)