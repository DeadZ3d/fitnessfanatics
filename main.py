from dotenv import load_dotenv
from sqlalchemy import select

from classes.questionnare_form import QuestionnaireForm
from functions.goal_selected import goal_selected
from functions.login_form_validation import login_form_validation
from functions.register_form_validation import register_form_validation
load_dotenv()
import click
from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_login import login_user, LoginManager, login_required, logout_user, current_user
from database.models import User, Goal
from functions.workoutgenerator import generate_workout, MUSCLE_GROUPS, EQUIPMENT, GOALS, EXPERIENCE, SESSION_LENGTHS
from functions.food_cache import prefetch_all
from functions.meal_plan_service import get_week_plan, regenerate_week_plan
from functions.meal_planner import ProfileIncomplete
from functions.questionnaire_goals import planner_goals
from functions.upgrade_meal_tables import upgrade_meal_tables
from functions.usda_api import UsdaApiError, fdc_url, search_foods
from classes.login_form import LoginForm
from classes.register_form import RegisterForm
from database_extension import bcrypt
from database.database import SessionLocal, Base, engine
from database_config import Config
app: Flask = Flask(__name__, template_folder='templates', static_folder='static', static_url_path='/static')

app.config.from_object(Config)
login_manager = LoginManager()
login_manager.init_app(app)
bcrypt.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'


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


@app.route('/register', methods=['GET', 'POST'])
def register():

    form = RegisterForm()

    if form.validate_on_submit():
        success, message = register_form_validation(form)

        if success:
            flash(message, 'success')
            return redirect(url_for('login'))
        flash(message, 'danger')

    return render_template('account_setup/register.html', form=form)


@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()

    if form.validate_on_submit():
        user = login_form_validation(
            form.email.data,
            form.password.data )

        if user is not None:
            login_user(user)

            flash('You are now logged in!', 'success')
            return redirect(url_for('setup_questionnaire'))

        flash('Invalid username or password.', 'error')

    return render_template('account_setup/login.html', form=form)


@login_manager.user_loader
def load_user(user_id):
    with SessionLocal() as session:

        user = session.get(User, user_id)

        if user is None:
            return None

        session.expunge(user)
        return user

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/profile', methods=['GET', 'POST'])
def profile():
    if request.method == 'POST':
        session['goals'] = {
            'goal': request.form.get('goal', 'Maintenance'),
            'experience': request.form.get('experience', 'Beginner'),
            'equipment': request.form.get('equipment', 'Dumbbells'),
            'minutes': int(request.form.get('minutes', 30)),
        }
        return redirect(url_for('home'))
    return render_template('profile/profile.html', goals=get_goals(), goal_options=GOALS,
                           experience_options=EXPERIENCE, equipment_options=EQUIPMENT,
                           minute_options=SESSION_LENGTHS)


@app.route('/goal_selection')
@login_required
def goal_selection():
    with SessionLocal() as session:

        user_id = int(current_user.get_id())
        goal = session.scalars(
            select(Goal).where(
            Goal.user_id == current_user.get_id())
        )

        print('Logged user', user_id)
        print('Goal found:', goal)

        if not goal:
            return redirect(url_for('setup_questionnaire'))

        return render_template('base/home.html', goal=goal)
@app.route('/about')
def about():
    return render_template('base/about.html')
@app.route('/')
def home():

    return render_template('base/home.html', goals=get_goals())


@app.route('/workouts')
def workouts():
    goals = get_goals()
    group = request.args.get('Workouts')
    workout = None
    if group:
        workout = generate_workout(group, goals['equipment'], goals['goal'], goals['experience'], goals['minutes'])
    return render_template('profile/workouts.html', groups=MUSCLE_GROUPS, group=group, workout=workout, goals=goals)

@app.route('/calorie_calculator')
def calorie_calculator():
    return render_template('profile/calorie_calculator.html')

# This week's meal plan. It follows the goal and experience chosen in Profile & Goals.
@app.route('/meals')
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
@app.route('/meals/regenerate', methods=['POST'])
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
    return redirect(url_for('meals'))


# Looks up the nutrition of any food on USDA FoodData Central
@app.route('/meals/foods')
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


# Getting the user's current goal
@app.route('/setup_questionnaire', methods=['GET', 'POST'])
@login_required
def setup_questionnaire():
    with SessionLocal() as session:

        existing_goal = session.scalar(
            select(Goal).where(
                Goal.user_id == int(current_user.get_id())
            )
        )

    # Go to home page if the user already has a goal
    if existing_goal is not None:
        # Use the saved goal for the workout and meal pages, unless
        # Profile & Goals has already set them in this session
        remember_goals(existing_goal.goal_type, keep_existing=True)
        return redirect(url_for('home'))


    form = QuestionnaireForm()

    if form.validate_on_submit():

        selected_goal = form.goal.data
        user_id = int(current_user.get_id())

        goal_selected(user_id, selected_goal)
        remember_goals(selected_goal, form.experience.data, form.duration.data)

        return redirect(url_for('home'))

    return render_template('account_setup/setup_questionnaire.html', form=form)

# Creates the database tables
@app.cli.command("init-db")
def init_db_command():
    Base.metadata.create_all(bind=engine)
    click.echo("Database tables initialized successfully.")

# Saves the nutrition of every food the meal planner uses (from USDA)
@app.cli.command("fetch-foods")
def fetch_foods_command():
    fetched, failed, error = prefetch_all()
    click.echo(f"{fetched} foods saved from USDA, {failed} still using estimates.")
    if error:
        click.echo(f"Stopped calling the API: {error}")

# Updates the meal planner tables of a database that was created before the
# meal planner existed. Stops without changing anything if they hold data.
@app.cli.command("upgrade-meal-tables")
def upgrade_meal_tables_command():
    try:
        click.echo(upgrade_meal_tables())
    except RuntimeError as exc:
        click.echo(str(exc))

if __name__ == '__main__':
    app.run(debug=True)
