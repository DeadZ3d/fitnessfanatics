from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from database.database import SessionLocal
from database.models import User, User_Authentication


def update_profile(user_id, form):

    try:
        with SessionLocal.begin() as session:

            # Find the user's account.
            user = session.get(User, user_id)

            if user is None:
                return False, 'User account not found.'

            # Find the user's authentication record.
            authentication = session.scalar(
                select(User_Authentication).where(
                    User_Authentication.user_id == user_id
                )
            )

            if authentication is None:
                return False, 'Authentication record not found.'

            # Update personal information.
            user.first_name = form.first_name.data.strip()
            user.last_name = form.last_name.data.strip()
            user.gender = form.gender.data
            user.age = form.age.data
            user.weight = form.weight.data
            user.height = form.height.data

            # Update email address.
            authentication.email = form.email.data.strip().lower()

        return True, 'Account information updated successfully.'

    except IntegrityError:
        return False, 'This email address is already in use.'
