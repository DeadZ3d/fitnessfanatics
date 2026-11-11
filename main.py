from imports import *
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
            return redirect(url_for('goal_selection'))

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

    user_id = int(current_user.get_id())

    with SessionLocal() as session:

        program = session.scalar(
            select(TrainingProgram).where(
                TrainingProgram.user_id == user_id
            )
        )

        if not program or program.goal_id is None:
            return redirect(url_for('setup_questionnaire'))

        program_id = program.program_id
        experience = program.experience
        frequency = program.frequency

        goal = session.get(Goal, program.goal_id)

        existing_workout_plan = session.scalar(
            select(WorkoutPlan.workout_plan_id).where(
                WorkoutPlan.program_id == program_id
            ).limit(1)
        )

        needs_workout_plans = existing_workout_plan is None
        print("PROGRAM ID:", program_id, flush=True)
        print("NEEDS WORKOUT PLANS:", needs_workout_plans, flush=True)

    if needs_workout_plans:
        print("GENERATING WORKOUT PLANS...", flush=True)

        generate_workout_plan(
            program_id=program_id,
            experience=experience,
            frequency=int(frequency)
        )

    return render_template('base/home.html', goal=goal)
@app.route('/about')
def about():
    return render_template('base/about.html')
@app.route('/')
def home():

    return render_template('base/home.html', goals=get_goals())



@app.route('/workouts')
@login_required
def workouts():
    user_id = int(current_user.get_id())

    selected_week = request.args.get('week', default=1, type=int)
    selected_day = request.args.get('day', default=0, type=int)

    if selected_week < 1 or selected_week > 12:
        selected_week = 1

    with SessionLocal() as session:
        program = session.scalar(
            select(TrainingProgram)
            .where(TrainingProgram.user_id == user_id)
            .order_by(TrainingProgram.program_id.desc())
        )

        if program is None:
            return redirect(url_for('setup_questionnaire'))

        workout_plans = session.scalars(
            select(WorkoutPlan)
            .options(
                selectinload(WorkoutPlan.exercises)
                .selectinload(WorkoutPlanExercises.exercise),
                selectinload(WorkoutPlan.exercises)
                .selectinload(WorkoutPlanExercises.workout_progression)
            )
            .where(WorkoutPlan.program_id == program.program_id)
        ).all()

        if workout_plans:
            selected_day = max(0, min(selected_day, len(workout_plans) - 1))
            selected_workout = workout_plans[selected_day]
        else:
            selected_workout = None

    return render_template(
        'profile/workouts.html', workout_plans=workout_plans, selected_workout=selected_workout, selected_day=selected_day, selected_week=selected_week)

@app.route('/calorie_calculator')
def calorie_calculator():
    return render_template('profile/calorie_calculator.html')

# Getting the user's current goal
@app.route('/setup_questionnaire', methods=['GET', 'POST'])
@login_required
def setup_questionnaire():

    form = QuestionnaireForm()

    if form.validate_on_submit():

        user_id = int(current_user.get_id())

        with SessionLocal() as session:
            existing_program = session.scalar(
                select(TrainingProgram).where(
                    TrainingProgram.user_id == user_id
                )
            )

            if existing_program:
                return redirect(url_for('home'))

        goal_id = goal_selected(
            user_id,
            form.goal.data
        )

        program_id = make_training_program(
            user_id=user_id,
            goal_id=goal_id,
            experience=form.experience.data,
            frequency=form.frequency.data,
            duration=form.duration.data,
            time_of_day=form.time_of_day.data,
            food_preferences=form.food_preferences.data
        )

        generate_workout_plan(
            program_id = program_id,
            experience = form.experience.data,
            frequency = int(form.frequency.data)
        )

        return redirect(url_for('home'))

    return render_template('account_setup/setup_questionnaire.html',form=form)

# Creates the database tables
@app.cli.command("init-db")
def init_db_command():
    Base.metadata.create_all(bind=engine)
    click.echo("Database tables initialized successfully.")

if __name__ == '__main__':
    app.run(debug=True)
