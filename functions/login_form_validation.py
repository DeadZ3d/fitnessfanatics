from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from database.database import SessionLocal
from database.models import User, User_Authentication
from database_extension import bcrypt


def login_form_validation(email, password):

    try:

        with SessionLocal() as session:
            authentication = session.scalar(
                select(User_Authentication).where(
                    User_Authentication.email == email
                )
            )

            if authentication is None:
                return None

            if not bcrypt.check_password_hash(
                    authentication.password,
                    password
            ):
                return None

            user = session.get(User, authentication.user_id)

            if user is None:
                return None

            session.expunge(user)

            return user

    except IntegrityError:
        return False, 'Unable to log in with provided credentials.'