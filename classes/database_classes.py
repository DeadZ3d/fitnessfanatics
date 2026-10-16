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

# Class for exercises table
class Exercises(db.Model):
    __tablename__ = 'exercises'
    exercise_id = db.Column('exercise_ID', db.Integer, primary_key=True)
    exercise_name = db.Column(db.String(50), nullable=False)
    muscle_group = db.Column(db.String(50), nullable=False)
    exercise_description = db.Column(db.String(200), nullable=False)
    equipment = db.Column(db.String(50), nullable=False)
    video_url = db.Column(db.LargeBinary(), nullable=False)

# Class for goal table
class Goals(db.Model):
    __tablename__ = 'goal'
    goal_id = db.Column('goal_ID', db.Integer, primary_key=True)
    id_user = db.Column(db.Integer, db.ForeignKey('users.users_ID'))
    goal_type = db.Column(db.String(50), nullable=False)
    target_value = db.Column(db.Integer, nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    deadline = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), nullable=False)

# Class for training program table
class TrainingProgram(db.Model):
    __tablename__ = 'training_program'
    program_id = db.Column('program_ID', db.Integer, primary_key=True)
    id_user = db.Column(db.Integer, db.ForeignKey('users.users_ID'))
    goal_id = db.Column(db.Integer, db.ForeignKey('goal.goal_ID'))
    name_program = db.Column(db.String(50), nullable=False)
    program_description = db.Column(db.String(200), nullable=False)

# Class for workout plan table
class WorkoutPlan(db.Model):
    __tablename__ = 'workout_plan'
    workout_plan_id = db.Column('workout_plan_ID', db.Integer, primary_key=True)
    exercise_id = db.Column(db.Integer, db.ForeignKey('exercises.exercise_ID'))
    id_program = db.Column(db.Integer, db.ForeignKey('training_program.program_ID'))
    set_target = db.Column(db.Integer, nullable=False)
    rep_target = db.Column(db.Integer, nullable=False)
    weight_target = db.Column(db.Integer, nullable=False)

# Class for workout plan exercises table
class WorkoutPlanExercises(db.Model):
    __tablename__ = 'workout_plan_exercises'
    workout_plan_exercise_id = db.Column('workout_plan_exercises', db.Integer, primary_key=True)
    exercise_id = db.Column(db.Integer, db.ForeignKey('exercises.exercise_ID'))
    id_workout_plan = db.Column(db.Integer, db.ForeignKey('workout_plan.workout_plan_id'))
    exercise_order = db.Column(db.Integer, nullable=False)
    set_target = db.Column(db.Integer, nullable=False)
    rep_target = db.Column(db.Integer, nullable=False)
    weight_target = db.Column(db.Integer, nullable=False)

# Class for meal plan table
class MealPlan(db.Model):
    __tablename__ = 'meal_plan'
    meal_plan_id = db.Column('meal_plan_ID', db.Integer, primary_key=True)
    goal_id = db.Column(db.Integer, db.ForeignKey('goal.goal_ID'))
    meal_plan_name = db.Column(db.String(50), nullable=False)



