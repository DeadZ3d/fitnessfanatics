from datetime import date
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from database.database import SessionLocal
from database.models import WorkoutLog


def edit_workout(user_id, form):

    # Retrieve and validate the selected date
    selected_date = date.fromisoformat(form.get('date') or '')

    # Retrieve the submitted workout log ID and exercise count
    workout_log_id = int(form.get('workout_log_id') or '')
    exercise_count = int(form.get('exercise_count') or '')

    with SessionLocal.begin() as session:

        # Retrieve the workout log belonging to the logged-in user
        workout_log = session.scalar(
            select(WorkoutLog)
            .where(
                WorkoutLog.workout_log_id == workout_log_id,
                WorkoutLog.user_id == user_id
            )
            .options(
                selectinload(WorkoutLog.workout_exercises)
            )
        )

        if workout_log is None:
            raise ValueError('Workout log not found.')

        # Make sure the submitted date matches the saved workout
        if workout_log.date_taken != selected_date:
            raise ValueError('Invalid workout date.')

        # Retrieve the logged exercises
        logged_exercises = {
            exercise.workout_log_exercises_id: exercise
            for exercise in workout_log.workout_exercises
        }

        # Check that the submitted exercise count matches
        if exercise_count != len(logged_exercises):
            raise ValueError('Invalid exercise submission.')

        submitted_ids = set()

        for index in range(exercise_count):

            exercise_id = int(
                form.get(f'workout_log_exercises_id_{index}') or ''
            )

            if exercise_id not in logged_exercises:
                raise ValueError('Invalid exercise submitted.')

            if exercise_id in submitted_ids:
                raise ValueError('Duplicate exercise submitted.')

            submitted_ids.add(exercise_id)

            sets_done = int(form.get(f'sets_{index}') or '')
            reps_done = int(form.get(f'reps_{index}') or '')
            weight_done = int(form.get(f'weight_{index}') or '')

            if sets_done <= 0 or reps_done <= 0 or weight_done < 0:
                raise ValueError('Invalid exercise values.')

            # Update the existing logged exercise
            exercise = logged_exercises[exercise_id]

            exercise.sets_done = sets_done
            exercise.reps_done = reps_done
            exercise.weight_done = weight_done

    return selected_date