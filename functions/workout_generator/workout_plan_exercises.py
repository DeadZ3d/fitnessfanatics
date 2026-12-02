from database.database import SessionLocal
from database.models import WorkoutPlanExercises, Exercises
from functions.workout_generator.exercises_progression import generate_exercises_progression


# Adding the exercises to the workout plan.
def add_exercise_to_workout_plan(
    workout_plan_id,
    exercise_id,
    exercise_order,
    set_target,
    rep_target,
    weight_target=0,
    age=None,
    experience=None
):
    with SessionLocal.begin() as session:
        plan_exercise = WorkoutPlanExercises(
            workout_plan_id=workout_plan_id,
            exercise_id=exercise_id,
            exercise_order=exercise_order,
            set_target=set_target,
            rep_target=rep_target,
            weight_target=weight_target
        )

        session.add(plan_exercise)
        session.flush()

        exercise = session.get(Exercises, exercise_id)
        if exercise is None:
            raise ValueError('Exercise not found.')

        generate_exercises_progression(
            session=session,
            workout_plan_exercises_id=plan_exercise.workout_plan_exercises_id,
            start_set=set_target,
            start_rep=rep_target,
            start_weight=weight_target,
            exercise=exercise,
            age=age,
            experience=experience
        )

        return plan_exercise.workout_plan_exercises_id
