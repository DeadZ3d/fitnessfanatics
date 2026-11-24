from __future__ import annotations
from datetime import date, datetime
from flask_login import UserMixin
from sqlalchemy import String,Integer,ForeignKey,Float,Date,DateTime,Boolean,CheckConstraint,UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database.database import Base

# User's Info
class User(Base, UserMixin):
    __tablename__ = 'users'

    user_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    first_name: Mapped[str] = mapped_column(String(50), nullable=False)
    last_name: Mapped[str] = mapped_column(String(50), nullable=False)
    gender: Mapped[str] = mapped_column(String(50), nullable=False)
    age: Mapped[int] = mapped_column(Integer, nullable=False)
    weight: Mapped[float] = mapped_column(Float, nullable=False)
    height: Mapped[float] = mapped_column(Float, nullable=False)
    account_created: Mapped[date] = mapped_column(Date, default=date.today)

    authentication: Mapped[User_Authentication | None] = relationship(back_populates='user')
    goals: Mapped[list[Goal]] = relationship(back_populates='user')
    programs: Mapped[list[TrainingProgram]] = relationship(back_populates='user')
    workout_logs: Mapped[list[WorkoutLog]] = relationship(back_populates='user')
    meal_logs: Mapped[list[MealLog]] = relationship(back_populates='user')

    def get_id(self):
        return str(self.user_id)

    __table_args__ = (
        CheckConstraint('age > 0'),
        CheckConstraint('weight > 0'),
        CheckConstraint('height > 0'),
        CheckConstraint("gender IN ('Male', 'Female')"),
    )

# User's login info
class User_Authentication(Base):
    __tablename__ = 'user_authentication'

    authentication_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    password: Mapped[str] = mapped_column(String(200), nullable=False)

    user_id: Mapped[int] = mapped_column(ForeignKey('users.user_id'), nullable=False, unique=True,)

    user: Mapped[User] = relationship(back_populates='authentication')

# User's Goal
class Goal(Base):
    __tablename__ = 'goal'

    goal_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    goal_type: Mapped[str] = mapped_column(String(50))
    target_value: Mapped[float] = mapped_column(Float, nullable=False)
    start_value: Mapped[float] = mapped_column(Float, nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    deadline: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(String(50), default='active', nullable=False)

    user_id: Mapped[int] = mapped_column(ForeignKey('users.user_id'), nullable=False)

    user: Mapped[User] = relationship(back_populates='goals')
    programs: Mapped[list[TrainingProgram]] = relationship(back_populates='goal')

    __table_args__ = (
        CheckConstraint('target_value > 0'),
        CheckConstraint('deadline > start_date'),
        CheckConstraint(
            'goal_type IN '
            "('Muscle Gain', 'Losing Weight', 'Maintaining')"
        ),
    )

# Current Training Program
class TrainingProgram(Base):
    __tablename__ = 'training_program'

    program_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    program_name: Mapped[str] = mapped_column(String(50), nullable=False)
    program_description: Mapped[str] = mapped_column(String(250), nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(String(50), default='active', nullable=False)
    experience: Mapped[str] = mapped_column(String(50), nullable=False)
    frequency: Mapped[int] = mapped_column(Integer, nullable=False)
    duration: Mapped[int] = mapped_column(Integer, nullable=False)
    time_of_day: Mapped[str] = mapped_column(String(15), nullable=False)
    food_preferences: Mapped[str | None] = mapped_column(String(40), nullable=True)

    user_id: Mapped[int] = mapped_column(ForeignKey('users.user_id'), nullable=False)
    goal_id: Mapped[int] = mapped_column(ForeignKey('goal.goal_id'), nullable=False)

    user: Mapped[User] = relationship(back_populates='programs')
    goal: Mapped[Goal] = relationship(back_populates='programs')
    cardio_sessions: Mapped[list[CardioSession]] = relationship(back_populates='program')
    workout_plan: Mapped[list[WorkoutPlan]] = relationship(back_populates='program')
    meal_plan: Mapped[MealPlan | None] = relationship(back_populates='program')

    __table_args__ = (
        CheckConstraint('end_date > start_date'),
    )

# Exercise List
class Exercises(Base):
    __tablename__ = 'exercises'

    exercise_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    exercise_name: Mapped[str] = mapped_column(String(50), nullable=False)
    muscle_group: Mapped[str] = mapped_column(String(50), nullable=False)
    exercise_description: Mapped[str] = mapped_column(String(250), nullable=False)
    equipment: Mapped[str] = mapped_column(String(50), nullable=False)
    experience: Mapped[str] = mapped_column(String(50), nullable=False)
    exercise_type: Mapped[str| None] = mapped_column(String(50), nullable=True)

    workout_plan_exercises: Mapped[list[WorkoutPlanExercises]] = relationship(back_populates='exercise')
    workout_log_exercises: Mapped[list[WorkoutLogExercises]] = relationship(back_populates='exercise')

    __table_args__ = (
        CheckConstraint(
            "experience IN ('Beginner', 'Intermediate', 'Advanced')"
        ),
    )

# Cardio Session based on the goal
class CardioSession(Base):
    __tablename__ = 'cardio_session'

    cardio_session_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    cardio_session_name: Mapped[str] = mapped_column(String(50), nullable=False)
    distance_target: Mapped[float] = mapped_column(Float, nullable=False)
    duration_target: Mapped[float] = mapped_column(Float, nullable=False)
    speed_target: Mapped[float] = mapped_column(Float, nullable=False)

    program_id: Mapped[int] = mapped_column(ForeignKey('training_program.program_id'), nullable=False)

    program: Mapped[TrainingProgram] = relationship(back_populates='cardio_sessions')
    logs: Mapped[list[CardioSessionLog]] = relationship(back_populates='cardio')

# Plan generated based on the goal
class WorkoutPlan(Base):
    __tablename__ = 'workout_plan'

    workout_plan_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workout_plan_name: Mapped[str] = mapped_column(String(50), nullable=False)
    workout_plan_description: Mapped[str] = mapped_column(String(250), nullable=False)
    day: Mapped[int] = mapped_column(Integer, nullable=False)

    program_id: Mapped[int] = mapped_column(ForeignKey('training_program.program_id'), nullable=False)

    program: Mapped[TrainingProgram] = relationship(back_populates='workout_plan')
    exercises: Mapped[list[WorkoutPlanExercises]] = relationship(back_populates='workout_plan')
    workout_logs: Mapped[list[WorkoutLog]] = relationship(back_populates='workout_plan')

    __table_args__ = (
        UniqueConstraint('program_id', 'day', name='unique_program_day'),
        CheckConstraint('day > 0', name='unique_day'),
    )
# Exercises of the plan generated based on the goal
class WorkoutPlanExercises(Base):
    __tablename__ = 'workout_plan_exercises'

    workout_plan_exercises_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    exercise_order: Mapped[int] = mapped_column(Integer, nullable=False)
    set_target: Mapped[int] = mapped_column(Integer, nullable=False)
    rep_target: Mapped[int] = mapped_column(Integer, nullable=False)
    weight_target: Mapped[int] = mapped_column(Integer)

    exercise_id: Mapped[int] = mapped_column(ForeignKey('exercises.exercise_id'), nullable=False)
    workout_plan_id: Mapped[int] = mapped_column(ForeignKey('workout_plan.workout_plan_id'), nullable=False,)

    exercise: Mapped[Exercises] = relationship(back_populates='workout_plan_exercises')
    workout_plan: Mapped[WorkoutPlan] = relationship(back_populates='exercises')
    workout_progression: Mapped[list['WorkoutProgression']] = relationship(back_populates='workout_plan_exercises')

    __table_args__ = (
        UniqueConstraint('workout_plan_id', 'exercise_order'),
        CheckConstraint('exercise_order > 0'),
        CheckConstraint('set_target > 0'),
        CheckConstraint('rep_target > 0'),
        CheckConstraint('weight_target >= 0')
    )

class WorkoutProgression(Base):
    __tablename__ = 'workout_progression'

    progression_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    week_num: Mapped[int] = mapped_column(Integer, nullable=False)
    set_target: Mapped[int] = mapped_column(Integer, nullable=False)
    rep_target: Mapped[int] = mapped_column(Integer, nullable=False)
    weight_target: Mapped[int] = mapped_column(Integer, nullable=False)

    workout_plan_exercises_id: Mapped[int] = mapped_column(
        ForeignKey('workout_plan_exercises.workout_plan_exercises_id'),
        nullable=False)

    workout_plan_exercises: Mapped['WorkoutPlanExercises'] = relationship(back_populates='workout_progression')

    __table_args__ = (
        UniqueConstraint('workout_plan_exercises_id', 'week_num'),
        CheckConstraint('week_num between 1 and 12'),
        CheckConstraint('set_target > 0'),
        CheckConstraint('rep_target > 0'),
        CheckConstraint('weight_target >= 0'),
    )

# Actual cardio session done
class CardioSessionLog(Base):
    __tablename__ = 'cardio_session_log'

    cardio_log_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    duration_taken: Mapped[float] = mapped_column(Float, nullable=False)
    distance_taken: Mapped[float] = mapped_column(Float, nullable=False)
    speed: Mapped[float | None] = mapped_column(Float)
    date_taken: Mapped[date] = mapped_column(Date, default=date.today)

    cardio_session_id: Mapped[int] = mapped_column(ForeignKey('cardio_session.cardio_session_id'), nullable=False)
    cardio: Mapped[CardioSession] = relationship(back_populates='logs')

    __table_args__ = (
        CheckConstraint('duration_taken > 0'),
        CheckConstraint('distance_taken > 0'),
    )

# Workout done or not
class WorkoutLog(Base):
    __tablename__ = 'workout_log'

    workout_log_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    date_taken: Mapped[date] = mapped_column(Date, default=date.today)
    status: Mapped[str] = mapped_column(String(50), default='completed', nullable=False)

    workout_plan_id: Mapped[int] = mapped_column(ForeignKey('workout_plan.workout_plan_id'),nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.user_id'), nullable=False)

    workout_plan: Mapped[WorkoutPlan] = relationship(back_populates='workout_logs')
    user: Mapped[User] = relationship(back_populates='workout_logs')
    workout_exercises: Mapped[list[WorkoutLogExercises]] = relationship(back_populates='workout_log')

# Exercises Done
class WorkoutLogExercises(Base):
    __tablename__ = 'workout_log_exercises'

    workout_log_exercises_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    sets_done: Mapped[int] = mapped_column(Integer, nullable=False)
    reps_done: Mapped[int] = mapped_column(Integer, nullable=False)
    weight_done: Mapped[int] = mapped_column(Integer, nullable=False)

    workout_log_id: Mapped[int] = mapped_column(ForeignKey('workout_log.workout_log_id'), nullable=False)
    exercise_id: Mapped[int] = mapped_column(ForeignKey('exercises.exercise_id'), nullable=False)

    workout_log: Mapped[WorkoutLog] = relationship(back_populates='workout_exercises')
    exercise: Mapped[Exercises] = relationship(back_populates='workout_log_exercises')

    __table_args__ = (
        CheckConstraint('sets_done > 0'),
        CheckConstraint('reps_done > 0'),
        CheckConstraint('weight_done >= 0'),
    )

# Meal Plan generated based on the goal.
# One plan per user per week (Monday to Sunday).
class MealPlan(Base):
    __tablename__ = 'meal_plan'

    meal_plan_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    meal_plan_name: Mapped[str] = mapped_column(String(50), nullable=False)
    meal_plan_description: Mapped[str] = mapped_column(String(250), nullable=False)
    week_start: Mapped[date] = mapped_column(Date, nullable=False)
    goal_type: Mapped[str] = mapped_column(String(50), nullable=False)
    experience: Mapped[str] = mapped_column(String(20), nullable=False)
    calorie_target: Mapped[int] = mapped_column(Integer, nullable=False)
    maintenance_calories: Mapped[int] = mapped_column(Integer, nullable=False)
    protein_target: Mapped[int] = mapped_column(Integer, nullable=False)
    carbs_target: Mapped[int] = mapped_column(Integer, nullable=False)
    fat_target: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, nullable=False)

    user_id: Mapped[int] = mapped_column(ForeignKey('users.user_id'), nullable=False, index=True)
    # Empty for now: training programs are not saved yet, so the meal plan
    # is tied to the user and the week instead.
    program_id: Mapped[int | None] = mapped_column(ForeignKey('training_program.program_id'), unique=True)

    program: Mapped[TrainingProgram | None] = relationship(back_populates='meal_plan')
    meals: Mapped[list[Meals]] = relationship(
        back_populates='meal_plan',
        cascade='all, delete-orphan',
        order_by='(Meals.day_index, Meals.meal_number)',
    )

    __table_args__ = (
        UniqueConstraint('user_id', 'week_start'),
    )

# Foods and their nutrition per 100 g. The values come from USDA FoodData
# Central, and each food is only fetched once because this table is the cache.
class FoodItems(Base):
    __tablename__ = 'food_items'

    food_item_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    food_item_name: Mapped[str] = mapped_column(String(200), nullable=False)
    calories_per_100g: Mapped[float | None] = mapped_column(Float)
    protein_per_100g: Mapped[float | None] = mapped_column(Float)
    carbs_per_100g: Mapped[float | None] = mapped_column(Float)
    fats_per_100g: Mapped[float | None] = mapped_column(Float)
    fdc_id: Mapped[int | None] = mapped_column(Integer, index=True)
    data_type: Mapped[str | None] = mapped_column(String(30))
    # The key of the food in functions/food_catalog.py
    catalog_key: Mapped[str | None] = mapped_column(String(50), unique=True)

    meal_plan_items: Mapped[list[MealPlanItems]] = relationship(back_populates='food_item')
    food_logs: Mapped[list[FoodItemLog]] = relationship(back_populates='food_item')

    __table_args__ = (
        CheckConstraint('calories_per_100g IS NULL OR calories_per_100g >= 0'),
        CheckConstraint('protein_per_100g IS NULL OR protein_per_100g >= 0'),
        CheckConstraint('carbs_per_100g IS NULL OR carbs_per_100g >= 0'),
        CheckConstraint('fats_per_100g IS NULL OR fats_per_100g >= 0'),
    )

# Meals from the generated meal plan (for example Monday's lunch)
class Meals(Base):
    __tablename__ = 'meals'

    meal_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    day_index: Mapped[int] = mapped_column(Integer, nullable=False)  # 0 = Monday
    meal_number: Mapped[int] = mapped_column(Integer, nullable=False)
    meal_name: Mapped[str] = mapped_column(String(50), nullable=False)

    meal_plan_id: Mapped[int] = mapped_column(ForeignKey('meal_plan.meal_plan_id'),nullable=False)

    meal_plan: Mapped[MealPlan] = relationship(back_populates='meals')
    items: Mapped[list[MealPlanItems]] = relationship(
        back_populates='meal',
        cascade='all, delete-orphan',
        order_by='MealPlanItems.item_order',
    )

    __table_args__ = (
        UniqueConstraint('meal_plan_id', 'day_index', 'meal_number'),
        CheckConstraint('day_index BETWEEN 0 AND 6'),
        CheckConstraint('meal_number BETWEEN 1 AND 5'),
    )

# Food recommended from the generated meal plan
# quantity is in grams (serving_unit), and the calories and macros are for that portion.
class MealPlanItems(Base):
    __tablename__ = 'meal_plan_items'

    meal_plan_item_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    item_order: Mapped[int] = mapped_column(Integer, nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    serving_unit: Mapped[str] = mapped_column(String(50), nullable=False, default='g')
    catalog_key: Mapped[str] = mapped_column(String(50), nullable=False)
    food_label: Mapped[str] = mapped_column(String(100), nullable=False)
    calories: Mapped[int] = mapped_column(Integer, nullable=False)
    protein: Mapped[float] = mapped_column(Float, nullable=False)
    carbs: Mapped[float] = mapped_column(Float, nullable=False)
    fat: Mapped[float] = mapped_column(Float, nullable=False)
    is_estimate: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    meal_id: Mapped[int] = mapped_column(ForeignKey('meals.meal_id'), nullable=False)
    # Empty when USDA could not be reached and approximate values were used.
    food_item_id: Mapped[int | None] = mapped_column(ForeignKey('food_items.food_item_id'))

    meal: Mapped[Meals] = relationship(back_populates='items')
    food_item: Mapped[FoodItems | None] = relationship(back_populates='meal_plan_items')

    __table_args__ = (
        CheckConstraint('quantity > 0', name='quantity_positive'),
        UniqueConstraint('meal_id', 'food_item_id', name='unique_food_item_id'),
    )

# Meals Taken
class MealLog(Base):
    __tablename__ = 'meal_log'

    meal_log_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    meal_number: Mapped[int] = mapped_column(Integer, nullable=False)
    date_taken: Mapped[date] = mapped_column(Date, default=date.today)

    user_id: Mapped[int] = mapped_column(ForeignKey('users.user_id'), nullable=False)

    user: Mapped[User] = relationship(back_populates='meal_logs')
    food_items: Mapped[list[FoodItemLog]] = relationship(back_populates='meal_log')

# Foods eaten
class FoodItemLog(Base):
    __tablename__ = 'food_item_log'

    food_eaten_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    quantity: Mapped[float] = mapped_column(Float, nullable=False)

    meal_log_id: Mapped[int] = mapped_column(ForeignKey('meal_log.meal_log_id'), nullable=False)
    food_item_id: Mapped[int] = mapped_column(ForeignKey('food_items.food_item_id'), nullable=False)

    meal_log: Mapped[MealLog] = relationship(back_populates='food_items')
    food_item: Mapped[FoodItems] = relationship(back_populates='food_logs')

    __table_args__ = (
        CheckConstraint('quantity > 0', name='food_log_positive_quantity'),
        UniqueConstraint('meal_log_id', name='meal_log_meal_id_uniq'),
    )
