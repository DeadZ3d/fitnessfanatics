import os
# Database config
BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

DATABASE_PATH = os.path.join(
    BASE_DIR, 'database', 'fitnessfanatics.db'
)


class Config:
    SECRET_KEY = os.environ.get(
        'SECRET_KEY', 'software-capstone'
    )

    SQLALCHEMY_DATABASE_URI = (
        'sqlite:///' + DATABASE_PATH.replace('\\', '/')
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False