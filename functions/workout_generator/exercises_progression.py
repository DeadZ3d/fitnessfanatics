
from database.models import WorkoutProgression


def get_weight_increment(exercise, age, experience):
    equipment = (exercise.equipment or 'None').strip()
    exercise_type = (exercise.exercise_type or 'Other').strip()

    compound_exercises = {
        'Squat', 'Deadlift', 'Hinge', 'Row',
        'Press', 'Lunge', 'Pull down', 'Vertical Pull'
    }

    is_compound = exercise_type in compound_exercises

    increments = {
        'Barbell': {'compound': 5, 'isolation': 2},
        'Dumbbell': {'compound': 2, 'isolation': 1},
        'Machine': {'compound': 5, 'isolation': 2},
        'Cable': {'compound': 5, 'isolation': 2},
        'Smith Machine': {'compound': 5, 'isolation': 2}
    }

    equipment_increments = increments.get(equipment)

    if equipment_increments is None:
        return 0

    category = 'compound' if is_compound else 'isolation'
    increment = equipment_increments[category]

    experience = experience.strip().lower()

    if experience == 'beginner':
        increment = max(1, increment // 2)

    if age >= 65:
        increment = 1
    elif age >= 50:
        increment = max(1, increment // 2)

    return increment


def get_rep_range(age, experience):
    experience = experience.strip().lower()

    if age >= 65:
        return 10, 15

    if age >= 50:
        return 8, 12

    if experience == 'advanced':
        return 6, 10

    return 8, 12


def generate_exercises_progression(
    session,
    workout_plan_exercises_id,
    start_set,
    start_rep,
    start_weight,
    exercise,
    age,
    experience
):
    min_reps, max_reps = get_rep_range(age, experience)

    weight_increment = get_weight_increment(
        exercise=exercise,
        age=age,
        experience=experience
    )

    current_reps = max(min_reps, min(start_rep, max_reps))
    current_weight = start_weight

    for week in range(1, 13):
        progression = WorkoutProgression(
            workout_plan_exercises_id=workout_plan_exercises_id,
            week_num=week,
            set_target=start_set,
            rep_target=current_reps,
            weight_target=current_weight
        )

        session.add(progression)

        if start_set <= 0:
            raise ValueError('Starting sets must be greater than zero.')

        if start_weight < 0:
            raise ValueError('Starting weight cannot be negative.')

        if age is None or age <= 0:
            raise ValueError('A valid age is required.')

        if not experience:
            raise ValueError('Experience level is required.')


        if current_reps + 2 > max_reps:
            current_reps = min_reps
            current_weight += weight_increment
        else:
            current_reps += 2
