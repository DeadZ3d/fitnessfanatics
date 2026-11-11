import random
from functions.workout_generator.get_exercises_experience import get_exercises_experience


def exercises_generator(
    experience,
    muscle_groups,
    requirements=None,
    exercise_num=6
):

    # Get exercises matching the user's experience
    exercises = get_exercises_experience(experience)

    # Filter exercises by muscle groups
    filtered_exercises = [
        exercise for exercise in exercises
        if exercise.muscle_group in muscle_groups
    ]

    if requirements is None:
        requirements = {}

    # Check that requirements don't exceed workout limit
    total_required = sum(requirements.values())

    if total_required > exercise_num:
        raise ValueError(
            f"Required exercise count ({total_required}) "
            f"exceeds workout limit ({exercise_num})."
        )

    selected_exercises = []

    # Keep track of selected exercise names and equipment
    selected_combinations = set()

    # Select required exercise types first
    for exercise_type, required_count in requirements.items():

        matching_exercises = [
            exercise for exercise in filtered_exercises
            if exercise.exercise_type == exercise_type
            and (
                exercise.exercise_name.lower(),
                (exercise.equipment or '').lower()
            ) not in selected_combinations
        ]

        if len(matching_exercises) < required_count:
            raise ValueError(
                f"Not enough '{exercise_type}' exercises available "
                f"for {muscle_groups}. "
                f"Found {len(matching_exercises)}, "
                f"needed {required_count}."
            )

        selected = random.sample(matching_exercises, required_count)

        for exercise in selected:
            selected_exercises.append(exercise)

            selected_combinations.add((
                exercise.exercise_name.lower(),
                (exercise.equipment or '').lower()
            ))

    # Find remaining exercises with different name/equipment combinations
    remaining_exercises = [
        exercise for exercise in filtered_exercises
        if (
            exercise.exercise_name.lower(),
            (exercise.equipment or '').lower()
        ) not in selected_combinations
    ]

    remaining_count = exercise_num - len(selected_exercises)

    if len(remaining_exercises) < remaining_count:
        raise ValueError(
            f"Not enough unique exercises available for {muscle_groups}. "
            f"Found {len(selected_exercises) + len(remaining_exercises)}, "
            f"needed {exercise_num}."
        )

    # Randomly fill the remaining workout slots
    additional_exercises = random.sample(
        remaining_exercises,
        remaining_count
    )

    selected_exercises.extend(additional_exercises)

    # Shuffle exercise order
    random.shuffle(selected_exercises)

    return selected_exercises
