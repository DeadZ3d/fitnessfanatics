from flask_login import LoginManager

from database.database import SessionLocal
from database.models import User

login_manager = LoginManager()

@login_manager.user_loader
def load_user(user_id):
    with SessionLocal() as session:

        user = session.get(User, user_id)

        if user is None:
            return None

        session.expunge(user)
        return user
