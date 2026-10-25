from dotenv import load_dotenv
load_dotenv()
import click
from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_login import login_user, LoginManager, login_required, logout_user
from sqlalchemy import select
from database.models import User, User_Authentication
from workoutgenerator import generate_workout, MUSCLE_GROUPS, EQUIPMENT, GOALS, EXPERIENCE, SESSION_LENGTHS
from classes.login_form import LoginForm
from classes.register_form import RegisterForm
from database_extension import bcrypt
from database.database import SessionLocal, Base, engine
from database_config import Config
app = Flask(__name__, template_folder='templates', static_folder='static', static_url_path='/static')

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


@app.route('/register', methods=['GET', 'POST'])
def register():

    form = RegisterForm()

    # Getting the data from the form and adding a new user into users table.
    if form.validate_on_submit():
        session = SessionLocal()

        try:
            # Create the user record.
            new_user = User(
                first_name=form.first_name.data,
                last_name=form.last_name.data,
                gender=form.gender.data,
                age=form.age.data,
                weight=form.weight.data,
                height=form.height.data,
            )

            session.add(new_user)
            session.flush()

            # Hash the password.
            hashed_password = bcrypt.generate_password_hash(
                form.password.data
            ).decode('utf-8')

            # Create the authentication record.
            new_auth = User_Authentication(
                user_id=new_user.user_id,
                email=form.email.data,
                password=hashed_password,
            )

            session.add(new_auth)
            session.commit()

            flash('Account created successfully!', 'success')
            return redirect(url_for('login'))

        except Exception:
            session.rollback()
            app.logger.exception('Registration failed')
            flash(
                'An error occurred while creating your account. Please try again.',
                'error'
            )

        finally:
            session.close()

    return render_template('register.html', form=form)



@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()

    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        password = form.password.data

        session = SessionLocal()

        try:
            statement = select(User_Authentication).where(
                User_Authentication.email == email
            )

            auth = session.scalar(statement)

            if auth and bcrypt.check_password_hash(
                    auth.password, password
            ):
                user = session.get(User, auth.user_id)

                if user:
                    login_user(user)
                    return redirect(url_for('home'))

            flash('Invalid email address or password.', 'error')

        except Exception:
            app.logger.exception('Login failed')
            flash('An error occurred while logging in.', 'error')

        finally:
            session.close()

    return render_template('login.html', form=form)

@login_manager.user_loader
def load_user(user_id):
    session = SessionLocal()

    try:
        return session.get(User, int(user_id))
    finally:
        session.close()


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
    return render_template('profile.html', goals=get_goals(), goal_options=GOALS,
                           experience_options=EXPERIENCE, equipment_options=EQUIPMENT,
                           minute_options=SESSION_LENGTHS)



@app.route('/about')
def about():
    return render_template('about.html')
@app.route('/')
def home():
    return render_template('home.html', goals=get_goals())


@app.route('/workouts')
def workouts():
    goals = get_goals()
    group = request.args.get('Workouts')
    workout = None
    if group:
        workout = generate_workout(group, goals['equipment'], goals['goal'], goals['experience'], goals['minutes'])
    return render_template('workouts.html', groups=MUSCLE_GROUPS, group=group, workout=workout, goals=goals)

@app.route('/calorie_calculator')
def calorie_calculator():
    return render_template('calorie_calculator.html')

@app.route('/setup_questionnaire')
def setup_questionnaire():
    return render_template('setup_questionnaire.html')

# Creates the database tables
@app.cli.command("init-db")
def init_db_command():
    Base.metadata.create_all(bind=engine)
    click.echo("Database tables initialized successfully.")

if __name__ == '__main__':
    app.run(debug=False)
