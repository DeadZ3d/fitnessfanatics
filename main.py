from flask import Flask, render_template, request, redirect, url_for, session
from workoutgenerator import generate_workout, MUSCLE_GROUPS, EQUIPMENT, GOALS, EXPERIENCE, SESSION_LENGTHS



app = Flask(__name__, template_folder='templates', static_folder='static', static_url_path='/static')
app.secret_key = 'dev'  # needed to remember the user's goals while they click around


def get_goals():
    # default answers if the user skipped the questions
    goals = {'goal': 'Maintenance', 'experience': 'Beginner', 'equipment': 'Dumbbells', 'minutes': 30}
    goals.update(session.get('goals', {}))
    return goals


@app.route('/register', methods=['GET', 'POST'])
def register():
    # demo only: nothing is checked or saved
    if request.method == 'POST':
        return redirect(url_for('profile'))
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    # demo only: nothing is checked or saved
    if request.method == 'POST':
        return redirect(url_for('profile'))
    return render_template('login.html')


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


if __name__ == '__main__':
    app.run(debug=True)
