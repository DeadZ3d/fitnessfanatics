from flask import Blueprint, render_template, url_for, redirect, flash, request
from flask_login import login_required, current_user
from blueprints.goals.routes import get_goals

logging_bp = Blueprint('logging', __name__)

@logging_bp.route('/logging')
@login_required
def logging():
    goals = get_goals()
    return render_template('profile/logging.html', goals=goals)
