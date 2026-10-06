from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import FlaskForm
from sqlalchemy.testing.pickleable import User
from wtforms import StringField, PasswordField, SubmitField
from wtforms.fields.simple import EmailField
from wtforms.validators import InputRequired, Length, ValidationError

app = Flask(__name__, template_folder='pages', static_folder='css', static_url_path='/css')

app.config['SECRET_KEY'] = 'software-capstone'
app.config['SQLALCHEMY_DATABASE_URI'] = (
    "mssql+pyodbc://Eltoni/fitnessfanatics"
    "?driver=ODBC+Driver+17+for+SQL+Server"
    "&trusted_connection=yes"
    "&TrustServerCertificate=yes"
)


db = SQLAlchemy(app)

class Users(db.Model):
    __tablename__ = 'users'

    Users_id = db.Column(db.Integer, primary_key=True)
    FirstName = db.Column(db.String(15), nullable=False)
    LastName = db.Column(db.String(20), nullable=False)
    Gender = db.Column(db.String(6), nullable=False)
    Age = db.Column(db.Integer(), nullable=False)
    Weight = db.Column(db.Float(), nullable=False)
    Height = db.Column(db.Float(), nullable=False)


class AuthenticationTable(db.Model):
    __tablename__ = 'authentication'
    Authentication_id = db.Column(db.Integer, primary_key=True)
    Users_id = db.Column(db.Integer, db.ForeignKey('users.Users_id'))
    Email = db.Column(db.String(50), nullable=False)
    Password = db.Column(db.String(50), nullable=False)

class RegisterForm(FlaskForm):
    first_name = StringField(validators=[InputRequired(),Length(min=3,max=15)], render_kw={"placeholder": "First Name"})
    last_name = StringField(validators=[InputRequired(), Length(min=4, max=25)], render_kw={"placeholder": "Last Name"})
    gender = StringField(validators=[InputRequired(),Length(min=4,max=6)], render_kw={"placeholder": "Gender"})
    age = StringField(validators=[InputRequired()], render_kw={"placeholder": "Age"})
    weight = StringField(validators=[InputRequired()], render_kw={"placeholder": "Weight"})
    height = StringField(validators=[InputRequired()], render_kw={"placeholder": "Height"})
    email = EmailField(validators=[InputRequired(), Length(min=14, max=50)], render_kw={"placeholder": "Email Address"})
    password = PasswordField(validators=[InputRequired(),Length(min=10,max=30)], render_kw={"placeholder": "Password"})

    submit = SubmitField('Sign Up')

    def validate_email(self, email):
       existing_email = User.query.filter_by(
           email=email.data).first()
       if existing_email:
           raise (ValidationError('Username already exists.Please choose another username.'))


class LoginForm(FlaskForm):
    email = EmailField(validators=[InputRequired(), Length(min=5, max=20)], render_kw={"placeholder": "Email Address"})
    password = PasswordField(validators=[InputRequired(),Length(min=10,max=30)], render_kw={"placeholder": "Password"})

    submit = SubmitField('Login')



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
            FirstName = form.first_name.data,
            LastName = form.last_name.data,
            Gender = form.gender.data,
            Age = form.age.data,
            Weight = form.weight.data,
            Height = form.height.data,
            Email = form.email.data,
        )

        db.session.add(user)
        db.session.flush()

        authentication = AuthenticationTable(
            Users_id = user.Users_id,
            Email = user.Email.data,
            Password = user.Password.data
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