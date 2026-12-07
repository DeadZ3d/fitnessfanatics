from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from database.database import SessionLocal
from database.models import (
    TrainingProgram,
    WorkoutLog,
    WorkoutPlan,
    WorkoutPlanExercises,
)
from functions.workout_generator.update_progression import update_progression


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

        # Retrieve the workout plan and its exercises
        workout_plan = session.scalar(
            select(WorkoutPlan)
            .where(
                WorkoutPlan.workout_plan_id == workout_log.workout_plan_id
            )
            .options(
                selectinload(WorkoutPlan.exercises)
                .selectinload(WorkoutPlanExercises.exercise)
            )
        )

        if workout_plan is None:
            raise ValueError('Workout plan not found.')

        # Retrieve the training program belonging to the user
        program = session.scalar(
            select(TrainingProgram)
            .where(
                TrainingProgram.program_id == workout_plan.program_id,
                TrainingProgram.user_id == user_id
            )
        )

        if program is None:
            raise ValueError('Training program not found.')

        # Match planned exercises by their exercise ID
        planned_exercises = {
            exercise.exercise_id: exercise
            for exercise in workout_plan.exercises
        }

        # Retrieve the logged exercises
        logged_exercises = {
            exercise.workout_log_exercises_id: exercise
            for exercise in workout_log.workout_exercises
        }

        # Check that the submitted exercise count matches
        if exercise_count != len(logged_exercises):
            raise ValueError('Invalid exercise submission.')

        submitted_ids = set()
        submitted_exercises = []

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

            # Retrieve the existing logged exercise
            exercise = logged_exercises[exercise_id]

            # Find its corresponding planned exercise
            plan_exercise = planned_exercises.get(exercise.exercise_id)

            if plan_exercise is None:
                raise ValueError('Exercise does not belong to this workout plan.')

            # Update the existing logged exercise
            exercise.sets_done = sets_done
            exercise.reps_done = reps_done
            exercise.weight_done = weight_done

            # Store the updated performance for progression
            submitted_exercises.append({
                'workout_plan_exercises_id': (
                    plan_exercise.workout_plan_exercises_id
                ),
                'exercise_id': exercise.exercise_id,
                'sets_done': sets_done,
                'reps_done': reps_done,
                'weight_done': weight_done
            })

        # Recalculate future progression using the edited performance
        update_progression(
            session=session,
            program=program,
            workout_plan=workout_plan,
            selected_date=selected_date,
            submitted_exercises=submitted_exercises
        )

    return selected_date