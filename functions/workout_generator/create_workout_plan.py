from database.database import SessionLocal
from database.models import WorkoutPlan

# Creates a new workout plan
def create_workout_plan(program_id, plan_name, plan_description):
    with SessionLocal() as session:

        workout_plan = WorkoutPlan(
            program_id=program_id,
            workout_plan_name=plan_name,
            workout_plan_description=plan_description
            )

        session.add(workout_plan)
        session.commit()

        return workout_plan.workout_plan_id