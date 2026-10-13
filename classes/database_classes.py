from flask_login import UserMixin
from database.database_extension import db
from datetime import date

# User's Class for users table

class Users(UserMixin, db.Model):
    __tablename__ = 'users'
    user_id = db.Column('users_ID', db.Integer, primary_key=True)
    first_name = db.Column(db.String(15), nullable=False)
    last_name = db.Column(db.String(20), nullable=False)
    gender = db.Column(db.String(6))
    age = db.Column(db.Integer)
    weight = db.Column(db.Integer)
    height = db.Column(db.Integer)
    account_created = db.Column(db.Date, nullable=False, default=date.today())

    def get_id(self):
        return str(self.user_id)

# Class for user_authentication table
class AuthenticationTable(db.Model):
    __tablename__ = 'user_authentication'
    authentication_id = db.Column('authentication_ID', db.Integer, primary_key=True)
    id_user = db.Column(db.Integer, db.ForeignKey('users.users_ID'))
    user_email = db.Column(db.String(50), nullable=False, unique=True)
    hashed_password = db.Column(db.String(60), nullable=False)


