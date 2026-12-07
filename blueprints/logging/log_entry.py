from sqlalchemy import select

from database.database import SessionLocal
from database.models import Goal, TrainingProgram


def get_log_data(user_id):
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

        # Get the goal with the training goal
        goal = session.get(Goal, program.goal_id)

    # Return the goal
    return goal