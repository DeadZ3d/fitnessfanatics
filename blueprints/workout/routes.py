from flask import Blueprint, abort, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from blueprints.workout.workouts_page_setup import get_workouts_page_data
from database.database import SessionLocal
from database.models import WorkoutPlan

workout_bp = Blueprint('workouts', __name__)

@workout_bp.route('/workouts')
@login_required
def workouts():
    user_id = int(current_user.get_id())

    selected_week = request.args.get('week', default=1, type=int)
    selected_day = request.args.get('day', default=0, type=int)

    page_data = get_workouts_page_data(
        user_id=user_id,
        selected_week=selected_week,
        selected_day=selected_day
    )

    if page_data is None:
        return redirect(url_for('goals.setup_questionnaire'))

    return render_template('profile/workouts.html', **page_data)


@workout_bp.route('/workouts<int:workout_id>')
@login_required
def view_workout(workout_id):
    with SessionLocal as session:
        workout = session.get(WorkoutPlan, workout_id)

        if workout is None:
            abort(404)

        return render_template('workouts/workouts.html', workout=workout)
