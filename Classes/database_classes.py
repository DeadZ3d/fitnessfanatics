from flask import Flask
from flask_sqlalchemy import SQLAlchemy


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