from sqlalchemy import select
from database.database import SessionLocal
from database.models import TrainingProgram
from functions.goal_selected import goal_selected
from functions.workout_generator.make_training_program import make_training_program
from functions.workout_generator.generate_workout_plan import generate_workout_plan


def create_training_setup(
    user_id,
    goal,
    experience,
    frequency,
    duration,
    time_of_day,
    food_preferences
):

    # Check whether the user already has a training program
    with SessionLocal() as session:
        existing_program = session.scalar(
            select(TrainingProgram).where(
                TrainingProgram.user_id == user_id
            )
        )

        if existing_program:
            return None

    # Create the user's goal
    goal_id = goal_selected(
        user_id,
        goal
    )

    # Create the training program
    program_id = make_training_program(
        user_id=user_id,
        goal_id=goal_id,
        experience=experience,
        frequency=frequency,
        duration=duration,
        time_of_day=time_of_day,
        food_preferences=food_preferences
    )

    # Generate the workout plans
    generate_workout_plan(
        program_id=program_id,
        experience=experience,
        frequency=frequency
    )

    return program_id