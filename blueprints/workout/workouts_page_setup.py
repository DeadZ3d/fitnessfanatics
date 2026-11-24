from sqlalchemy import select
from sqlalchemy.orm import selectinload
from database.database import SessionLocal
from database.models import (
    TrainingProgram,
    WorkoutPlan,
    WorkoutPlanExercises
)


def get_workouts_page_data(user_id, selected_week, selected_day):

    # We are assuming for now that the plan is a 12week plan.
    if selected_week < 1 or selected_week > 12:
        selected_week = 1

    with SessionLocal() as session:

        program = session.scalar(
            select(TrainingProgram)
            .where(TrainingProgram.user_id == user_id)
            .order_by(TrainingProgram.program_id.desc())
        )

        if program is None:
            return None

        workout_plans = session.scalars(
            select(WorkoutPlan)
            .options(
                selectinload(WorkoutPlan.exercises)
                .selectinload(WorkoutPlanExercises.exercise),
                selectinload(WorkoutPlan.exercises)
                .selectinload(WorkoutPlanExercises.workout_progression)
            )
            .where(WorkoutPlan.program_id == program.program_id)
            .order_by(WorkoutPlan.workout_plan_id)
        ).all()

        # Check if the selected day is in the range
        # (based on the workout split)
        if workout_plans:
            selected_day = max(
                0,
                min(selected_day, len(workout_plans) - 1)
            )
            selected_workout = workout_plans[selected_day]
        else:
            selected_workout = None

        #Return the workout plan.
        return {
            'workout_plans': workout_plans,
            'selected_workout': selected_workout,
            'selected_day': selected_day,
            'selected_week': selected_week
        }