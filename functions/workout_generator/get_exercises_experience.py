from sqlalchemy import select

from database.models import Exercises


# Gets exercises for the user's experience level
def get_exercises_experience(session, experience):

    user_experience = {
        'Beginner': ['Beginner'],
        'Intermediate': ['Beginner', 'Intermediate'],
        'Advanced': ['Beginner', 'Intermediate', 'Advanced']
    }

    allowed_exercises = user_experience.get(experience)

    if allowed_exercises is None:
        raise ValueError(f'Invalid experience level: {experience}')

    exercises = session.scalars(
        select(Exercises).where(
            Exercises.experience.in_(allowed_exercises)
        )
    ).all()

    return exercises
