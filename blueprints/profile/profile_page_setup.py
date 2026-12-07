from sqlalchemy import select

from database.database import SessionLocal
from database.models import (
    Goal,
    TrainingProgram,
    User,
    User_Authentication,
    WorkoutPlan,
)


def get_profile_page_data(user_id):

    with SessionLocal() as session:

        user = session.get(User, user_id)

        authentication = session.scalar(
            select(User_Authentication)
            .where(User_Authentication.user_id == user_id)
        )

        program = session.scalar(
            select(TrainingProgram)
            .where(
                TrainingProgram.user_id == user_id,
                TrainingProgram.status == 'active'
            )
            .order_by(TrainingProgram.start_date.desc())
        )

        goal = None
        experience = None
        workout_plans = []

        if program:
            experience = program.experience
            goal = session.get(Goal, program.goal_id)

            workout_plans = session.scalars(
                select(WorkoutPlan)
                .where(
                    WorkoutPlan.program_id == program.program_id
                )
                .order_by(WorkoutPlan.workout_plan_id)
            ).all()

        return {
            'user': user,
            'email': authentication.email if authentication else None,
            'goal': goal,
            'experience': experience,
            'workout_plans': workout_plans
        }