from database.models import WorkoutPlan


# Creates a new workout plan
def create_workout_plan(
    session,
    program_id,
    plan_name,
    plan_description,
    day
):

    workout_plan = WorkoutPlan(
        program_id=program_id,
        workout_plan_name=plan_name,
        workout_plan_description=plan_description,
        day=day
    )

    session.add(workout_plan)
    session.flush()

    return workout_plan.workout_plan_id
