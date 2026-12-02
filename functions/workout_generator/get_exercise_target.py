from functions.workout_generator.exercises_progression import get_rep_range


def get_exercise_targets(age, experience, exercise):

    user_experience = experience.strip().lower()
    exercise_experience = exercise.experience.strip().lower()

    # Determine starting sets
    if age >= 65:
        sets = 2
    else:
        sets = 3

    # Adjust sets based on user experience
    if user_experience == 'beginner':
        sets = min(sets, 3)

    elif user_experience in ('intermediate', 'advanced'):
        sets = min(sets + 1, 4)

    # Adjust sets based on exercise difficulty
    if exercise_experience == 'beginner':
        sets = min(sets, 3)

    elif exercise_experience == 'advanced' and user_experience == 'beginner':
        sets = min(sets, 2)

    # Use the same rep range as the progression generator
    min_reps, max_reps = get_rep_range(
        age=age,
        experience=experience
    )

    # Start in the middle of the rep range
    reps = (min_reps + max_reps) // 2

    return {
        'set_target': sets,
        'rep_target': reps
    }