from sqlalchemy import select
from sqlalchemy.orm import selectinload

from database.database import SessionLocal
from database.models import WorkoutLog, WorkoutLogExercises


def get_workout_history(user_id):

    with SessionLocal() as session:

        workout_logs = session.scalars(
            select(WorkoutLog)
            .where(WorkoutLog.user_id == user_id)
            .order_by(
                WorkoutLog.date_taken.desc(),
                WorkoutLog.workout_log_id.desc()
            )
            .options(
                selectinload(WorkoutLog.workout_plan),

                selectinload(WorkoutLog.workout_exercises)
                .selectinload(WorkoutLogExercises.exercise)
            )
        ).all()

        history = []

        for workout_log in workout_logs:

            history.append({
                'workout_log_id': workout_log.workout_log_id,
                'date_taken': workout_log.date_taken,
                'status': workout_log.status,
                'workout_plan_name': workout_log.workout_plan.workout_plan_name,
                'day': workout_log.workout_plan.day,

                'exercises': [
                    {
                        'exercise_name': exercise.exercise.exercise_name,
                        'sets': exercise.sets_done,
                        'reps': exercise.reps_done,
                        'weight': exercise.weight_done
                    }
                    for exercise in workout_log.workout_exercises
                ]
            })

        return history
