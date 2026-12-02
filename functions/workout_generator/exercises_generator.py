import random

from functions.workout_generator.get_exercises_experience import (
    get_exercises_experience
)


def exercises_generator(
    experience,
    muscle_groups,
    requirements=None,
    exercise_num=6,
    preferred_muscle_groups=None,
    exclude_exercise_ids=None
):

    # Get exercises based on experience
    exercises = get_exercises_experience(experience)

    # Prepare optional preferences and exclusions
    if requirements is None:
        requirements = {}

    if preferred_muscle_groups is None:
        preferred_muscle_groups = []

    if exclude_exercise_ids is None:
        exclude_exercise_ids = set()

    # Filter exercises by muscle groups and excluded IDs
    filtered_exercises = [
        exercise for exercise in exercises
        if exercise.muscle_group in muscle_groups
        and exercise.exercise_id not in exclude_exercise_ids
    ]

    # Check that requirements don't exceed workout limit
    total_required = sum(requirements.values())

    if total_required > exercise_num:
        raise ValueError(
            f'Required exercise count ({total_required}) '
            f'exceeds workout limit ({exercise_num}).'
        )

    selected_exercises = []

    # Keep track of selected exercise names and equipment
    selected_combinations = set()

    # Prioritize required exercise types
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
                f'for {muscle_groups}. '
                f'Found {len(matching_exercises)}, '
                f'needed {required_count}.'
            )

        selected = random.sample(matching_exercises, required_count)

        for exercise in selected:
            selected_exercises.append(exercise)

            selected_combinations.add((
                exercise.exercise_name.lower(),
                (exercise.equipment or '').lower()
            ))

    # Find remaining exercises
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
            f'Not enough unique exercises available for {muscle_groups}. '
            f'Found {len(selected_exercises) + len(remaining_exercises)}, '
            f'needed {exercise_num}.'
        )

    # Separate preferred exercises from other exercises
    preferred_exercises = [
        exercise for exercise in remaining_exercises
        if exercise.muscle_group in preferred_muscle_groups
    ]

    other_exercises = [
        exercise for exercise in remaining_exercises
        if exercise.muscle_group not in preferred_muscle_groups
    ]

    # Select preferred exercises first
    preferred_count = min(remaining_count, len(preferred_exercises))

    additional_exercises = random.sample(
        preferred_exercises,
        preferred_count
    )

    # Fill any remaining slots with other exercises
    remaining_count -= preferred_count

    if remaining_count > 0:
        additional_exercises.extend(
            random.sample(other_exercises, remaining_count)
        )

    selected_exercises.extend(additional_exercises)

    return selected_exercises