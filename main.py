from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_login import login_user, LoginManager, login_required, logout_user
from workoutgenerator import generate_workout, MUSCLE_GROUPS, EQUIPMENT, GOALS, EXPERIENCE, SESSION_LENGTHS
from classes.login_form import LoginForm
from classes.register_form import RegisterForm
from classes.database_classes import AuthenticationTable, Users
from database.database_extension import db, bcrypt
from database.database_config import Config

app = Flask(__name__, template_folder='templates', static_folder='static', static_url_path='/static')

app.config.from_object(Config)
db.init_app(app)
bcrypt.init_app(app)

# Started for the whole login process
# having sessions for the users while logged in
# doesn't do anything for now.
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
        try:
            new_user = Users(
                first_name = form.first_name.data,
                last_name = form.last_name.data,
                gender = form.gender.data,
                age = form.age.data,
                weight = form.weight.data,
                height = form.height.data,
            )

            db.session.add(new_user)
            db.session.flush()

            # Hashing the password given from the user.
            hashed_password = bcrypt.generate_password_hash(form.password.data).decode('utf-8')

            # Adding a new record into user_authentication table with the hashed password and email.
            new_auth = AuthenticationTable(
                id_user = new_user.user_id,
                user_email = form.email.data,
                hashed_password = hashed_password
                )

            db.session.add(new_auth)
            db.session.commit()

            # If no problem did occur, confirm that the account was created.
            print('New account created successfully!')
            return redirect(url_for('login'))

        # Give error when something goes wrong.
        except Exception:
            db.session.rollback()
            app.logger.error('Registration failed!!!')
            raise

    return render_template('register.html', form=form)



@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()

    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        password = form.password.data

        # Check if the email is already with a user account.
        auth = AuthenticationTable.query.filter_by(
            user_email=email
        ).first()

        if auth and bcrypt.check_password_hash(
            auth.hashed_password, password
        ):
            user = db.session.get(Users, auth.id_user)

            if user:
                login_user(user)

                return redirect(url_for('home'))

        flash('Invalid email or password.', 'error')

    return render_template('login.html', form=form)


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(Users, int(user_id))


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

if __name__ == '__main__':
    app.run(debug=True)
