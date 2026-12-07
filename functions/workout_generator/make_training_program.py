from datetime import date, timedelta

from database.models import TrainingProgram


# Creates a new training program using the supplied database session
def make_training_program(
    session,
    user_id,
    goal_id,
    experience,
    frequency,
    duration,
    time_of_day,
    food_preferences
):

    today = date.today()

    training_program = TrainingProgram(
        program_name='Personalized Training Program',
        program_description='A personalized 12-week training program.',
        start_date=today,
        end_date=today + timedelta(days=90),
        user_id=user_id,
        goal_id=goal_id,
        experience=experience,
        frequency=frequency,
        duration=duration,
        time_of_day=time_of_day,
        food_preferences=food_preferences
    )

    session.add(training_program)
    session.flush()

    return training_program.program_id
