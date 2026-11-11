from functions.workout_generator.exercises_generator import exercises_generator
from functions.workout_generator.workout_plan_exercises import add_exercise_to_workout_plan
from functions.workout_generator.create_workout_plan import create_workout_plan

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
    }

}


def generate_workout_plan(
    program_id,
    experience,
    frequency,
    existing_plan_names=None
):

    if frequency == 2:
        workout_split = upper_lower

    elif frequency == 3:
        workout_split = ppl

    elif frequency == 4:
        workout_split = bro_split

    else:
        raise ValueError('Frequency must be between 2 and 4.')

    # Convert existing plan names to lowercase to compare
    existing_plan_names = {
        name.strip().lower()
        for name in (existing_plan_names or [])
    }

    for plan_name, muscle_groups in workout_split.items():

        # Skip plan if already exists
        if plan_name.strip().lower() in existing_plan_names:
            continue

        plan_id = create_workout_plan(
            program_id=program_id,
            plan_name=plan_name,
            plan_description=f'{plan_name} workout'
        )

        requirements = workout_requirements.get(plan_name, {})

        exercises = exercises_generator(
            experience=experience,
            muscle_groups=muscle_groups,
            requirements=requirements,
            exercise_num=6
        )

        for order, exercise in enumerate(exercises, start=1):

            add_exercise_to_workout_plan(
                workout_plan_id=plan_id,
                exercise_id=exercise.exercise_id,
                exercise_order=order,
                set_target=4,
                rep_target=8,
                weight_target=20
            )
