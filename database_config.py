# Database configurations
# Setting the path and SECRET_KEY PATH

import os
from dotenv import load_dotenv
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