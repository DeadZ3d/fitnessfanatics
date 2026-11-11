# all the imports needed in main.py

from dotenv import load_dotenv
from sqlalchemy import select
from classes.questionnare_form import QuestionnaireForm
from functions.workout_generator.generate_workout_plan import generate_workout_plan
from functions.workout_generator.make_training_program import make_training_program
from functions.goal_selected import goal_selected
from functions.login_form_validation import login_form_validation
from functions.register_form_validation import register_form_validation

load_dotenv()
import click
from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_login import login_user, LoginManager, login_required, logout_user, current_user
from database.models import User, Goal, User_Authentication
from classes.login_form import LoginForm
from classes.register_form import RegisterForm
from database_extension import bcrypt
from database.database import SessionLocal, Base, engine
from database_config import Config
from functions.workout_generator.create_workout_plan import create_workout_plan
from database.models import TrainingProgram, WorkoutPlan
from sqlalchemy.orm import selectinload
from functions.workout_generator.generate_workout_plan import generate_workout_plan
from database.models import WorkoutPlanExercises
from functions.workout_generator.get_exercises_experience import get_exercises_experience
from functions.food_cache import prefetch_all
from functions.meal_plan_service import get_week_plan, regenerate_week_plan
from functions.meal_planner import ProfileIncomplete
from functions.upgrade_meal_tables import upgrade_meal_tables
from functions.usda_api import UsdaApiError, fdc_url, search_foods
from classes.training_program_setup import create_training_setup
from classes.goal_selection_setup import get_goal_selection_data
from classes.profile_page_setup import get_profile_page_data
from classes.workouts_page_setup import get_workouts_page_data