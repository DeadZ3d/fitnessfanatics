from sqlalchemy import select
from sqlalchemy.orm import selectinload

from database.database import SessionLocal
from database.models import (
    TrainingProgram,
    WorkoutLog,
    WorkoutLogExercises,
    WorkoutPlan,
    WorkoutPlanExercises,
)
from functions.workout_log.get_progression import get_progression


def get_workout_for_date(user_id, selected_date):

    with SessionLocal() as session:

        # Retrieve the user's latest training program
        program = session.scalar(
            select(TrainingProgram)
            .where(TrainingProgram.user_id == user_id)
            .order_by(TrainingProgram.program_id.desc())
        )

        if program is None:
            return None

        progression_week = get_progression(
            start_date=program.start_date,
            selected_date=selected_date
        )

        # Retrieve the workout plans in their training sequence
        workout_plans = session.scalars(
            select(WorkoutPlan)
            .where(WorkoutPlan.program_id == program.program_id)
            .order_by(WorkoutPlan.day)
            .options(
                selectinload(WorkoutPlan.exercises)
                .selectinload(WorkoutPlanExercises.exercise),

                selectinload(WorkoutPlan.exercises)
                .selectinload(WorkoutPlanExercises.workout_progression)
            )
        ).all()

        if not workout_plans:
            return None

        # Check whether a workout has already been logged
        # on the selected date
        existing_log = session.scalar(
            select(WorkoutLog)
            .where(
                WorkoutLog.user_id == user_id,
                WorkoutLog.date_taken == selected_date,
                WorkoutLog.workout_plan_id.in_(
                    [plan.workout_plan_id for plan in workout_plans]
                )
            )
            .options(
                selectinload(WorkoutLog.workout_plan)
                .selectinload(WorkoutPlan.exercises)
                .selectinload(WorkoutPlanExercises.exercise),

                selectinload(WorkoutLog.workout_exercises)
                .selectinload(WorkoutLogExercises.exercise)
            )
        )

        # If a workout already exists, display its actual logged data
        if existing_log:

            return {
                'is_logged': True,
                'workout_log_id': existing_log.workout_log_id,
                'workout_plan_name': existing_log.workout_plan.workout_plan_name,
                'day': existing_log.workout_plan.day,
                'date_taken': existing_log.date_taken,
                'status': existing_log.status,

                'exercises': [
                    {
                        'workout_log_exercises_id': log_exercise.workout_log_exercises_id,
                        'exercise_name': log_exercise.exercise.exercise_name,
                        'sets': log_exercise.sets_done,
                        'reps': log_exercise.reps_done,
                        'weight': log_exercise.weight_done
                    }
                    for log_exercise in existing_log.workout_exercises
                ]
            }

        # Find the most recent workout logged before the selected date
        previous_log = session.scalar(
            select(WorkoutLog)
            .join(WorkoutPlan)
            .where(
                WorkoutLog.user_id == user_id,
                WorkoutLog.date_taken < selected_date,
                WorkoutPlan.program_id == program.program_id
            )
            .order_by(
                WorkoutLog.date_taken.desc(),
                WorkoutLog.workout_log_id.desc()
            )
        )

        # Determine the next workout in the rotation
        if previous_log is None:
            next_workout = workout_plans[0]

        else:
            previous_day = previous_log.workout_plan.day

            next_workout = next(
                (
                    plan for plan in workout_plans
                    if plan.day > previous_day
                ),
                workout_plans[0]
            )

        # Return the planned workout and its default exercise targets

        # Return the planned workout with the correct weekly targets
        return {
            'is_logged': False,
            'workout_plan_id': next_workout.workout_plan_id,
            'workout_plan_name': next_workout.workout_plan_name,
            'day': next_workout.day,
            'progression_week': progression_week,

            'exercises': [
                {
                    'workout_plan_exercises_id': exercise.workout_plan_exercises_id,
                    'exercise_name': exercise.exercise.exercise_name,

                    # Find the progression record for the selected week
                    'sets': next(
                        (
                            progression.set_target
                            for progression in exercise.workout_progression
                            if progression.week_num == progression_week
                        ),
                        exercise.set_target
                    ),

                    'reps': next(
                        (
                            progression.rep_target
                            for progression in exercise.workout_progression
                            if progression.week_num == progression_week
                        ),
                        exercise.rep_target
                    ),

                    'weight': next(
                        (
                            progression.weight_target
                            for progression in exercise.workout_progression
                            if progression.week_num == progression_week
                        ),
                        exercise.weight_target
                    )
                }
                for exercise in sorted(
                    next_workout.exercises,
                    key=lambda item: item.exercise_order
                )
            ]
        }

