from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from database.database import SessionLocal
from database.models import User, User_Authentication
from database_extension import bcrypt


def register_form_validation(form):

        try:
            with SessionLocal() as session:

                existing_user = session.scalar(
                select(User_Authentication).where(
                    User_Authentication.email == form.email.data
                    )
                )

            if existing_user:
                return False, 'A user with that email already exists.'

            new_user=User(
                first_name=form.first_name.data,
                last_name=form.last_name.data,
                gender=form.gender.data,
                age=form.age.data,
                weight=form.weight.data,
                height=form.height.data,
                )

            session.add(new_user)
            session.flush()

            # Hash the password.
            hashed_password = bcrypt.generate_password_hash(
                form.password.data
            ).decode('utf-8')

            # Create the authentication record.
            new_auth = User_Authentication(
                user_id=new_user.user_id,
                email=form.email.data,
                password=hashed_password,
            )

            session.add(new_auth)
            session.commit()

            return True, 'Account created successfully.'

        except IntegrityError:
            return False, 'Error! Unable to create an account.'