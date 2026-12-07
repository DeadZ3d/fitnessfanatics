from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from database.database import SessionLocal
from database.models import (
    TrainingProgram,
    WorkoutLog,
    WorkoutLogExercises,
    WorkoutPlan,
)
from functions.workout_generator.update_progression import update_progression


def save_workout(user_id, form):

    # Retrieve and validate the selected date
    selected_date = date.fromisoformat(form.get('date') or '')

    with SessionLocal.begin() as session:

        # Retrieve the user's latest training program
        program = session.scalar(
            select(TrainingProgram)
            .where(TrainingProgram.user_id == user_id)
            .order_by(TrainingProgram.program_id.desc())
        )

        if program is None:
            raise ValueError('No training program found.')

        # Retrieve the submitted workout plan
        workout_plan_id = int(form.get('workout_plan_id') or '')

        workout_plan = session.scalar(
            select(WorkoutPlan)
            .where(
                WorkoutPlan.workout_plan_id == workout_plan_id,
                WorkoutPlan.program_id == program.program_id
            )
            .options(
                selectinload(WorkoutPlan.exercises)
            )
        )

        if workout_plan is None:
            raise ValueError('Invalid workout plan.')

        # Check whether a workout already exists for this date
        existing_log = session.scalar(
            select(WorkoutLog)
            .where(
                WorkoutLog.user_id == user_id,
                WorkoutLog.date_taken == selected_date
            )
        )

        if existing_log:
            raise ValueError(
                'You have already logged a workout for this date.'
            )

        # Prepare the submitted exercise values
        planned_exercises = sorted(
            workout_plan.exercises,
            key=lambda exercise: exercise.exercise_order
        )

        exercise_count = int(form.get('exercise_count') or '')

        if exercise_count != len(planned_exercises):
            raise ValueError('Invalid exercise submission.')

        submitted_exercises = []

        for index, exercise in enumerate(planned_exercises):

            submitted_exercise_id = int(
                form.get(f'workout_plan_exercises_id_{index}') or ''
            )

            # Make sure the exercise belongs to this workout plan
            if submitted_exercise_id != exercise.workout_plan_exercises_id:
                raise ValueError('Invalid exercise submitted.')

            sets_done = int(form.get(f'sets_{index}') or '')
            reps_done = int(form.get(f'reps_{index}') or '')
            weight_done = int(form.get(f'weight_{index}') or '')

            if sets_done <= 0 or reps_done <= 0 or weight_done < 0:
                raise ValueError('Please enter valid exercise values.')

            submitted_exercises.append({
                'workout_plan_exercises_id': exercise.workout_plan_exercises_id,
                'exercise_id': exercise.exercise_id,
                'sets_done': sets_done,
                'reps_done': reps_done,
                'weight_done': weight_done
            })

        # Create the workout log
        workout_log = WorkoutLog(
            date_taken=selected_date,
            status='completed',
            workout_plan_id=workout_plan.workout_plan_id,
            user_id=user_id
        )

        session.add(workout_log)
        session.flush()

        # Create a log entry for each exercise
        for exercise in submitted_exercises:

            workout_log_exercise = WorkoutLogExercises(
                workout_log_id=workout_log.workout_log_id,
                exercise_id=exercise['exercise_id'],
                sets_done=exercise['sets_done'],
                reps_done=exercise['reps_done'],
                weight_done=exercise['weight_done']
            )

            session.add(workout_log_exercise)

        # Update the workout progression using actual performance.
        update_progression(
            session=session,
            program=program,
            workout_plan=workout_plan,
            selected_date=selected_date,
            submitted_exercises=submitted_exercises
        )

    return selected_date
