from flask import Blueprint, render_template, url_for, redirect, request
from flask_login import login_required, current_user
from classes.workouts_page_setup import get_workouts_page_data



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