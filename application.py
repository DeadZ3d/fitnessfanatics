from flask import Flask, render_template
from Classes.database_classes import AuthenticationTable, Users
from Classes.login_form import LoginForm
from Classes.register_form import RegisterForm
from db import db
from Classes.db_config import Config


app = Flask(__name__, template_folder='pages', static_folder='css', static_url_path='/css')

# connecting to the database
app.config.from_object(Config)
db.init_app(app)

@app.route('/')
def home():
    return render_template('home.html')


@app.route('/page2')
def page2():
    return render_template('page2.html')


@app.route('/page3')
def page3():
    return render_template('page3.html')

@app.route('/register', methods=['GET', 'POST'])
def sign_up():
    form = RegisterForm()

    if form.validate_on_submit():
        user = Users(
            FirstName=form.first_name.data,
            LastName=form.last_name.data,
            Gender=form.gender.data,
            Age=form.age.data,
            Weight=form.weight.data,
            Height=form.height.data,
            Email=form.email.data,
        )

        db.session.add(user)
        db.session.flush()

        authentication = AuthenticationTable(
            Users_id=user.Users_id,
            Email=user.Email.data,
            Password=user.Password.data
        )

        db.session.add(authentication)
        db.session.commit()

        return 'Registration Successful'

    return render_template('register.html', form=form)

@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()


    if form.validate_on_submit():

        authentication = AuthenticationTable.query.filter_by(
            Email = form.email.data
        ).first()

        if authentication:
            return 'Login Successful'

        return 'Login Unsuccessful. Please check email and password'


    return render_template('login.html', form=form)



if __name__ == '__main__':
    app.run(debug=True)