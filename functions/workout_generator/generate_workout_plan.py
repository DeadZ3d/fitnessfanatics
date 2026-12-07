from database.models import TrainingProgram, User
from functions.workout_generator.create_workout_plan import create_workout_plan
from functions.workout_generator.exercises_generator import exercises_generator
from functions.workout_generator.get_exercise_target import get_exercise_targets
from functions.workout_generator.get_start_weight import get_starting_weight
from functions.workout_generator.workout_plan_exercises import (
    add_exercise_to_workout_plan,
)

# The following are the workout splits.
upper_lower = {
    'Upper Body': [
        'Chest', 'Back', 'Biceps', 'Triceps',
        'Front Delt', 'Rear Delt', 'Side Delt', 'Traps'
    ],
    'Lower Body': [
        'Quads', 'Hamstrings', 'Glutes', 'Calf', 'Hip', 'Abs'
    ]
}

ppl = {
    'Push': [
        'Chest', 'Front Delt', 'Side Delt', 'Triceps'
    ],
    'Pull': [
        'Back', 'Biceps', 'Rear Delt', 'Traps'
    ],
    'Legs': [
        'Quads', 'Hamstrings', 'Glutes', 'Calf', 'Hip', 'Abs'
    ]
}

bro_split = {
    'Chest': [
        'Chest',
    ],
    'Back': [
        'Back', 'Traps'
    ],
    'Legs': [
        'Quads', 'Hamstrings', 'Glutes', 'Calf', 'Hip', 'Abs'
    ],
    'Arms': [
        'Biceps', 'Triceps', 'Front Delt', 'Side Delt', 'Rear Delt'
    ]

}

lower_body_focus_3 = {
    'Lower Body A': [
        'Quads', 'Hamstrings', 'Glutes', 'Calf', 'Hip', 'Abs'
    ],
    'Upper Body': [
        'Chest', 'Back', 'Biceps', 'Triceps',
        'Front Delt', 'Rear Delt', 'Side Delt', 'Traps'
    ],
    'Lower Body B': [
        'Quads', 'Hamstrings', 'Glutes', 'Calf', 'Hip', 'Abs'
    ]
}

lower_body_focus_4 = {
    'Lower Body A': [
        'Quads', 'Hamstrings', 'Glutes', 'Calf', 'Hip', 'Abs'
    ],
    'Upper Body A': [
        'Chest', 'Front Delt', 'Side Delt', 'Triceps'
    ],
    'Lower Body B': [
        'Quads', 'Hamstrings', 'Glutes', 'Calf', 'Hip', 'Abs'
    ],
    'Upper Body B': [
        'Back', 'Biceps', 'Rear Delt', 'Traps'
    ]
}


five_day_split = {
    'Chest': [
        'Chest'
    ],
    'Back': [
        'Back', 'Traps'
    ],
    'Legs': [
        'Quads', 'Hamstrings', 'Glutes', 'Calf', 'Hip', 'Abs'
    ],
    'Arms': [
        'Biceps', 'Triceps'
    ],
    'Shoulders': [
        'Front Delt', 'Side Delt', 'Rear Delt', 'Traps'
    ]
}


# Dictionary containing some requirement exercises
# based on the muscle group worked.
workout_requirements = {

    'Chest': {
        'Press': 1,
        'Fly': 1
    },

    'Back': {
        'Row': 1,
        'Vertical Pull': 1
    },

    'Arms': {
        'Curl': 1,
        'Extension': 1
    },

    'Legs': {
        'Squat': 1,
        'Hinge': 1,
        'Curl': 1,
        'Raise': 1
    },

    'Push': {
        'Press': 1,
        'Raise': 1,
        'Fly': 1
    },

    'Pull': {
        'Row': 1,
        'Vertical Pull': 1,
        'Curl': 1
    },

    'Upper Body': {
        'Press': 1,
        'Fly': 1,
        'Row': 1,
        'Vertical Pull': 1
    },

    'Lower Body': {
        'Squat': 1,
        'Hinge': 1,
        'Curl': 1,
        'Raise': 1
    },

    'Shoulders': {
        'Press': 1,
        'Raise': 1
    },

}


def generate_workout_plan(
    session,
    program_id,
    experience,
    frequency,
    existing_plan_names=None
):

    # Get the user's age and gender through their program
    program = session.get(TrainingProgram, program_id)

    if program is None:
        raise ValueError('Training program not found.')

    user = session.get(User, program.user_id)

    if user is None:
        raise ValueError('User not found.')

    age = user.age
    gender = user.gender

    if age < 30:
        age_group = 'under_30'
    elif age < 50:
        age_group = '30_49'
    elif age < 65:
        age_group = '50_64'
    else:
        age_group = '65_plus'

    # Check if to use a lower body focused routine
    lower_body_focus = (
        str(gender).strip().lower() == 'female'
        and age_group in ('under_30', '30_49')
    )

    # Select workout split
    if frequency == 2:
        workout_split = upper_lower
    elif frequency == 3:
        workout_split = lower_body_focus_3 if lower_body_focus else ppl
    elif frequency == 4:
        workout_split = lower_body_focus_4 if lower_body_focus else bro_split
    elif frequency == 5:
        workout_split = five_day_split
    else:
        raise ValueError('Frequency must be between 2 and 5.')

    # Normalize existing plan names
    existing_plan_names = {
        name.strip().lower()
        for name in (existing_plan_names or [])
    }

    # Track exercises selected for Lower Body A
    lower_body_selected_ids = set()

    for day, (plan_name, muscle_groups) in enumerate(
        workout_split.items(), start=1
    ):

        if plan_name.strip().lower() in existing_plan_names:
            continue

        # Create workout plan
        plan_id = create_workout_plan(
            session=session,
            program_id=program_id,
            plan_name=plan_name,
            plan_description=f'{plan_name} workout',
            day=day
        )

        # Select requirements for the workout
        if plan_name.startswith('Lower Body'):
            requirements = workout_requirements['Lower Body']
        elif plan_name == 'Upper Body A':
            requirements = workout_requirements['Push']
        elif plan_name == 'Upper Body B':
            requirements = workout_requirements['Pull']
        elif plan_name.startswith('Upper Body'):
            requirements = workout_requirements['Upper Body']
        else:
            requirements = workout_requirements.get(plan_name, {})

        exercise_num = 6

        if lower_body_focus and frequency == 2:
            if plan_name == 'Lower Body':
                exercise_num = 7
            else:
                exercise_num = 5

        # Default exercise preferences
        preferred_muscle_groups = None
        exclude_exercise_ids = None

        # Personalize lower body workouts
        if lower_body_focus and plan_name == 'Lower Body A':
            preferred_muscle_groups = ['Quads', 'Glutes']

        elif lower_body_focus and plan_name == 'Lower Body B':
            preferred_muscle_groups = ['Hamstrings', 'Glutes']
            exclude_exercise_ids = lower_body_selected_ids

        # Generate exercises
        exercises = exercises_generator(
            session=session,
            experience=experience,
            muscle_groups=muscle_groups,
            requirements=requirements,
            exercise_num=exercise_num,
            preferred_muscle_groups=preferred_muscle_groups,
            exclude_exercise_ids=exclude_exercise_ids
        )

        # Remember exercises selected for Lower Body A
        if lower_body_focus and plan_name == 'Lower Body A':
            lower_body_selected_ids.update(
                exercise.exercise_id for exercise in exercises
            )

        # Add exercises to workout plan
        for order, exercise in enumerate(exercises, start=1):

            targets = get_exercise_targets(
                age=age,
                experience=experience,
                exercise=exercise
            )

            starting_weight = get_starting_weight(
                exercise=exercise,
                age=age,
                gender=gender,
                experience=experience
            )

            add_exercise_to_workout_plan(
                session=session,
                workout_plan_id=plan_id,
                exercise_id=exercise.exercise_id,
                exercise_order=order,
                set_target=targets['set_target'],
                rep_target=targets['rep_target'],
                weight_target=starting_weight,
                age=age,
                experience=experience
            )
