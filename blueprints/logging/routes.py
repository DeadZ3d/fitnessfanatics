from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from blueprints.goals.routes import get_goals
from functions.meal_plan_generator.meal_plan_service import get_week_plan
from functions.workout_log.get_workout_date import get_workout_for_date
from functions.workout_log.get_workout_log import get_workout_history
from functions.workout_log.save_workout_done import save_workout
from functions.workout_log.edit_workout_done import edit_workout
from functions.meal_log.save_meal_taken import save_meal
from functions.meal_log.edit_meal_taken import edit_meal
from functions.meal_log.get_meal_for_day import get_meals_for_date


logging_bp = Blueprint('logging', __name__)


@logging_bp.route('/logging', methods=['GET', 'POST'])
@login_required
def logging():

    user_id = int(current_user.get_id())

    # Get the selected date
    selected_date_string = request.values.get('date')

    if selected_date_string:
        try:
            selected_date = date.fromisoformat(selected_date_string)
        except ValueError:
            selected_date = date.today()
    else:
        selected_date = date.today()

    if request.method == 'POST':

        log_type = request.form.get('log_type')

        if log_type == 'workout':

            try:
                selected_date = save_workout(
                    user_id=user_id,
                    form=request.form
                )

                flash('Workout saved successfully!', 'success')

                return redirect(
                    url_for(
                        'logging.logging',
                        date=selected_date.isoformat()
                    )
                )

            except (ValueError, TypeError):
                flash(
                    'Unable to save workout. Please check your entries.',
                    'error'
                )

        elif log_type == 'edit_workout':

            try:
                selected_date = edit_workout(
                    user_id=user_id,
                    form=request.form
                )

                flash('Workout updated successfully!', 'success')

                return redirect(
                    url_for(
                        'logging.logging',
                        date=selected_date.isoformat()
                    )
                )

            except (ValueError, TypeError):
                flash(
                    'Unable to update workout. Please check your entries.',
                    'error'
                )


        elif log_type == 'meal':

            try:
                print("MEAL SAVE BRANCH REACHED")
                selected_date = save_meal(user_id=user_id, form=request.form)
                print("MEAL SAVED FOR DATE:", selected_date)
                flash('Meal saved successfully!', 'success')

                return redirect(url_for('logging.logging', date=selected_date.isoformat(), section='meals'))

            except (ValueError, TypeError) as error:
                print("MEAL SAVE ERROR:", error)
                flash('Unable to save meal. Please check your entries.',

                    'error'
                )

        elif log_type == 'edit_meal':
            try:
                selected_date = edit_meal(
                    user_id=user_id,
                    form=request.form
                )

                flash('Meal updated successfully!', 'success')

                return redirect(url_for(
                    'logging.logging',
                    date=selected_date.isoformat(),
                    section='meals'
                ))

            except (ValueError, TypeError) as error:
                flash(str(error), 'error')

                return redirect(url_for(
                    'logging.logging',
                    date=selected_date.isoformat(),
                    section='meals'
                ))

    # Retrieve the workout for the selected date
    workout = get_workout_for_date(
        user_id=user_id,
        selected_date=selected_date
    )

    # Retrieve the meal plan for the selected date
    meal_plan, meal_api_error, was_rebuilt = get_week_plan(
        current_user,
        get_goals(),
        today=selected_date
    )

    logged_meals = get_meals_for_date(
        user_id=user_id,
        selected_date=selected_date
    )

    # Find the meals planned for the selected date
    meal_day = next(
        (
            day for day in meal_plan['days']
            if day['date'] == selected_date
        ),
        None
    )

    return render_template(
        'profile/logging.html',
        selected_date=selected_date,
        workout=workout,
        meal_plan=meal_plan,
        meal_day=meal_day,
        logged_meals=logged_meals
    )


@logging_bp.route('/workout-history')
@login_required
def workout_history():

    user_id = int(current_user.get_id())

    history = get_workout_history(user_id)

    return render_template(
        'profile/workout_history.html',
        history=history
    )
