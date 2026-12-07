
from functions.login_form_validation import login_form_validation
from functions.register_form_validation import register_form_validation


def create_test_account(app, test_form):
    with app.app_context():
        success, message = register_form_validation(test_form)

    assert success is True, message


def test_login_success(app, test_session, test_form):
    create_test_account(app, test_form)

    with app.app_context():
        user = login_form_validation(
            'test@example.com',
            'TestPassword123!'
        )

    assert user is not None
    assert user.first_name == 'Test'


def test_login_incorrect_password(app, test_session, test_form):
    create_test_account(app, test_form)

    with app.app_context():
        user = login_form_validation(
            'test@example.com',
            'WrongPassword123!'
        )

    assert user is None


def test_login_email_not_found(app, test_session):
    with app.app_context():
        user = login_form_validation(
            'unknown@example.com',
            'TestPassword123!'
        )

    assert user is None
