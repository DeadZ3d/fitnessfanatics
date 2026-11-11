from sqlalchemy import select
from database.database import SessionLocal
from database.models import Exercises

# Getting the exercises experience.
def get_exercises_experience(experience):

    user_experience = {
        'Beginner': ['Beginner'],
        'Intermediate': ['Beginner', 'Intermediate'],
        'Advanced': ['Beginner', 'Intermediate', 'Advanced']
    }

    allowed_exercises = user_experience.get(experience)

    if allowed_exercises is None:
        raise ValueError(f'Invalid experience level: {experience}')

    with SessionLocal() as session:

        exercises = session.scalars(
            select(Exercises).where(
                Exercises.experience.in_(allowed_exercises)
        )
        ).all()

        return exercises