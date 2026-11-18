from flask import Blueprint, render_template
from blueprints.goals.routes import get_goals

home_bp = Blueprint('home', __name__)



@home_bp.route('/about')
def about():
    return render_template('base/about.html')
@home_bp.route('/')
def home():

    return render_template('base/home.html', goals=get_goals())
