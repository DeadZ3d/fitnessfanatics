import os
os.environ.setdefault('SECRET_KEY', 'testing-secret-key')
import pytest
from flask import Flask
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
import functions.workout_log.save_workout_done as save_workout_module
from database.database import Base
from database_config import bcrypt
import blueprints.workout.training_program_setup as training_setup_module
import functions.register_form_validation as registration_module
import functions.login_form_validation as login_module





@pytest.fixture
def app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'testing-secret-key'
    app.config['WTF_CSRF_ENABLED'] = False

    bcrypt.init_app(app)

    return app


@pytest.fixture
def test_session():
    engine = create_engine(
        'sqlite://',
        connect_args={'check_same_thread': False},
        poolclass=StaticPool
    )

    Base.metadata.create_all(engine)

    TestSession = sessionmaker(
        bind=engine,
        expire_on_commit=False
    )

    original_registration_session = registration_module.SessionLocal
    original_login_session = login_module.SessionLocal

    registration_module.SessionLocal = TestSession
    login_module.SessionLocal = TestSession

    original_workout_session = save_workout_module.SessionLocal
    save_workout_module.SessionLocal = TestSession

    original_training_setup_session = training_setup_module.SessionLocal
    training_setup_module.SessionLocal = TestSession

    try:
        yield TestSession
    finally:
        registration_module.SessionLocal = original_registration_session
        login_module.SessionLocal = original_login_session
        save_workout_module.SessionLocal = original_workout_session
        training_setup_module.SessionLocal = original_training_setup_session
        Base.metadata.drop_all(engine)
        engine.dispose()


@pytest.fixture
def test_form():
    class Field:
        def __init__(self, data):
            self.data = data

    class Form:
        pass

    form = Form()
    form.first_name = Field('Test')
    form.last_name = Field('User')
    form.gender = Field('Female')
    form.age = Field(28)
    form.weight = Field(65)
    form.height = Field(165)
    form.email = Field('test@example.com')
    form.password = Field('TestPassword123!')

    return form
