from sqlalchemy import select
from database.database import SessionLocal
from database.models import TrainingProgram, Goal, WorkoutPlan
from functions.workout_generator.generate_workout_plan import generate_workout_plan


def get_goal_selection_data(user_id):

    with SessionLocal() as session:

        # Gets the training program
        program = session.scalar(
            select(TrainingProgram)
            .where(TrainingProgram.user_id == user_id)
            .order_by(TrainingProgram.program_id.desc())
        )

        if not program or program.goal_id is None:
            return None

        program_id = program.program_id
        experience = program.experience
        frequency = int(program.frequency)

        # Get the goal with the training goal
        goal = session.get(Goal, program.goal_id)

        # Gets the names of workout plans that already exist for this program
        existing_plan_names = session.scalars(
            select(WorkoutPlan.workout_plan_name)
            .where(WorkoutPlan.program_id == program_id)
        ).all()

    # Generate the new workout plan
    generate_workout_plan(
        program_id=program_id,
        experience=experience,
        frequency=frequency,
        existing_plan_names=existing_plan_names
    )

    # Return the goal
    return goal