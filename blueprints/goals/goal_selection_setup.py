from sqlalchemy import select
from sqlalchemy.orm import selectinload

from database.database import SessionLocal
from database.models import Goal, TrainingProgram, WorkoutPlan


def get_goal_selection_data(user_id):

    with SessionLocal() as session:

        # Retrieve the user's most recent training program
        program = session.scalar(
            select(TrainingProgram)
            .where(TrainingProgram.user_id == user_id)
            .order_by(TrainingProgram.program_id.desc())
            .options(
                selectinload(TrainingProgram.workout_plan)
                .selectinload(WorkoutPlan.exercises)
            )
        )

        # Check whether a training program exists
        if not program or program.goal_id is None:
            return None

        # Check if the correct number of workout plans exists
        if len(program.workout_plan) != program.frequency:
            return None

        # Check that every workout plan contains exercises
        for workout_plan in program.workout_plan:
            if not workout_plan.exercises:
                return None

        # Retrieve the goal
        goal = session.get(Goal, program.goal_id)

        return goal
