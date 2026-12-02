
from functions.register_form_validation import register_form_validation
from database.database import SessionLocal
from database.models import User_Authentication


def test_registration_success(app, test_session, test_form):
    with app.app_context():
        success, message = register_form_validation(test_form)

    assert success is True
    assert message == 'Account created successfully.'

    with test_session() as session:
        user = session.query(User_Authentication).filter_by(
            email='test@example.com'
        ).first()

        assert user is not None
        assert user.email == 'test@example.com'


def test_registration_duplicate_email(app, test_session, test_form):
    with app.app_context():
        first_result = register_form_validation(test_form)

        assert first_result[0] is True

        second_result = register_form_validation(test_form)

    assert second_result[0] is False
    assert second_result[1] == 'A user with that email already exists.'
