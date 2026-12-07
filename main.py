import click
from flask import Flask

from blueprints.authentication.login_manager import login_manager
from blueprints.authentication.routes import authentication_bp
from blueprints.goals.routes import goals_bp
from blueprints.home.routes import home_bp
from blueprints.logging.routes import logging_bp
from blueprints.meals.routes import meals_bp
from blueprints.profile.routes import profile_bp
from blueprints.workout.routes import workout_bp
from database.database import Base, engine
from database_config import Config, bcrypt
from functions.meal_plan_generator.food_cache import prefetch_all
from functions.meal_plan_generator.upgrade_meal_tables import upgrade_meal_tables

app: Flask = Flask(__name__, template_folder='templates', static_folder='static', static_url_path='/static')

app.config.from_object(Config)
bcrypt.init_app(app)
login_manager.login_view = 'authentication.login'
login_manager.init_app(app)


app.register_blueprint(authentication_bp)
app.register_blueprint(goals_bp)
app.register_blueprint(home_bp)
app.register_blueprint(meals_bp)
app.register_blueprint(profile_bp)
app.register_blueprint(workout_bp)
app.register_blueprint(logging_bp)

# Creates the database tables
@app.cli.command("init-db")
def init_db_command():
    Base.metadata.create_all(bind=engine)
    click.echo("Database tables initialized successfully.")

# Saves the nutrition of every food the meal planner uses (from USDA)
@app.cli.command("fetch-foods")
def fetch_foods_command():
    fetched, failed, error = prefetch_all()
    click.echo(f"{fetched} foods saved from USDA, {failed} still using estimates.")
    if error:
        click.echo(f"Stopped calling the API: {error}")

# Updates the meal planner tables of a database that was created before the
# meal planner existed. Stops without changing anything if they hold data.
@app.cli.command("upgrade-meal-tables")
def upgrade_meal_tables_command():
    try:
        click.echo(upgrade_meal_tables())
    except RuntimeError as exc:
        click.echo(str(exc))

if __name__ == '__main__':
    app.run(debug=True)