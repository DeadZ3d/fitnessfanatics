# Database configurations
# Setting the path and SECRET_KEY PATH
import os

from dotenv import load_dotenv
from flask_bcrypt import Bcrypt

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATABASE_PATH = os.path.join(
    BASE_DIR, 'database', 'fitnessfanatics.db'
)


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY')

    if not SECRET_KEY:
        raise RuntimeError('SECRET_KEY not set')

    SQLALCHEMY_DATABASE_URI = (
        'sqlite:///' + DATABASE_PATH.replace('\\', '/')
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # USDA FoodData Central key for the meal planner and food search.
    # Free at https://fdc.nal.usda.gov/api-key-signup. DEMO_KEY works for
    # trying things out, but it only allows 30 requests an hour.
    USDA_API_KEY = os.environ.get('USDA_API_KEY', 'DEMO_KEY')



bcrypt = Bcrypt()