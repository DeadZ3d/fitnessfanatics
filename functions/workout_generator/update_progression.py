from sqlalchemy import select

from database.models import User, WorkoutProgression
from functions.workout_generator.exercises_progression import (
    get_rep_range,
    get_weight_increment,
)


def update_progression(
    session,
    program,
    workout_plan,
    selected_date,
    submitted_exercises
):
    days_since_start = (selected_date - program.start_date).days
    current_week = (days_since_start // 7) + 1

    # Only update progression within the 12-week program.
    if current_week < 1 or current_week > 12:
        return

    user = session.get(User, program.user_id)

    if user is None:
        raise ValueError('User not found.')

    age = user.age
    experience = program.experience

    if age is None:
        raise ValueError('User age is required.')

    # Get the user's rep range.
    _min_reps, max_reps = get_rep_range(
        age=age,
        experience=experience
    )

    # Match submitted exercises to their planned exercises.
    planned_exercises = {
        exercise.workout_plan_exercises_id: exercise
        for exercise in workout_plan.exercises
    }

    for logged in submitted_exercises:

        plan_exercise = planned_exercises.get(
            logged['workout_plan_exercises_id']
        )

        if plan_exercise is None:
            continue

        # Find the current week's progression.
        current_progression = session.scalar(
            select(WorkoutProgression).where(
                WorkoutProgression.workout_plan_exercises_id
                == plan_exercise.workout_plan_exercises_id,
                WorkoutProgression.week_num == current_week
            )
        )

        if current_progression is None:
            continue

        target_sets = current_progression.set_target
        target_reps = current_progression.rep_target
        target_weight = current_progression.weight_target

        sets_done = logged['sets_done']
        reps_done = logged['reps_done']
        weight_done = logged['weight_done']

        # Use the same weight increment as the initial progression.
        increment = get_weight_increment(
            exercise=plan_exercise.exercise,
            age=age,
            experience=experience
        )

        # Check if the user completed the target or not.
        completed_target = (
            sets_done >= target_sets
            and reps_done >= target_reps
            and weight_done >= target_weight
        )

        significant_struggle = (
            sets_done <= target_sets - 2
            or reps_done <= target_reps - 3
        )

        # Choose the next weight.
        if significant_struggle:
            next_weight = max(0, weight_done - increment)

        else:
            next_weight = weight_done

        # Get all progression records.
        future_progressions = session.scalars(
            select(WorkoutProgression)
            .where(
                WorkoutProgression.workout_plan_exercises_id
                == plan_exercise.workout_plan_exercises_id,
                WorkoutProgression.week_num > current_week
            )
            .order_by(WorkoutProgression.week_num)
        ).all()

        # Recalculate future weights.
        current_weight = next_weight
        previous_reps = current_progression.rep_target

        for progression in future_progressions:

            # Increase weight only after reaching the top
            # of the rep range.
            if completed_target and previous_reps >= max_reps:
                current_weight += increment

            progression.weight_target = current_weight

            previous_reps = progression.rep_target
