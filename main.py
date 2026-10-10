from flask import Flask, render_template, url_for



app = Flask(__name__, template_folder='templates', static_folder='static', static_url_path='/static')

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/workouts')
def workouts():
    return render_template('workouts.html')

@app.route('/meals')
def meals():
    return render_template('meals.html')

@app.route('/quicklogs')
def quicklogs():
    return render_template('quicklogs.html')

@app.route('/progress')
def progress():
    return render_template('progress.html')

@app.route('/profile')
def profile():
    return render_template('profile.html')

@app.route('/register')
def register():
    return render_template('register.html')

@app.route('/login')
def login():
    return render_template('login.html')


if __name__ == '__main__':
    app.run(debug=True)