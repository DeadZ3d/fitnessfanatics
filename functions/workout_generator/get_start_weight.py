
def get_starting_weight(exercise, age, gender, experience):

    equipment = (exercise.equipment or 'None').strip()
    exercise_type = (exercise.exercise_type or 'Other').strip()

    compound_exercises = {
        'Squat',
        'Deadlift',
        'Hinge',
        'Row',
        'Press',
        'Lunge',
        'Pull down',
        'Vertical Pull'
    }

    is_compound = exercise_type in compound_exercises

    # Conservative baseline weights in kg.
    starting_weights = {
        'Barbell': {
            'compound': 20,
            'isolation': 10
        },
        'Dumbbell': {
            'compound': 5,
            'isolation': 2
        },
        'Machine': {
            'compound': 10,
            'isolation': 5
        },
        'Cable': {
            'compound': 5,
            'isolation': 2.5
        },
        'Smith Machine': {
            'compound': 10,
            'isolation': 5
        }
    }

    # Bodyweight exercises have 0 starting weight.
    if equipment == 'None':
        return 0

    equipment_weights = starting_weights.get(equipment)

    if equipment_weights is None:
        return 0

    weight_category = 'compound' if is_compound else 'isolation'

    weight = equipment_weights[weight_category]

    # Make changes based on experience.
    experience_multipliers = {
        'Beginner': 1.0,
        'Intermediate': 1.1,
        'Advanced': 1.2
    }

    experience_multiplier = experience_multipliers.get(experience)

    if experience_multiplier is None:
        raise ValueError(f'Invalid experience level: {experience}')

    weight *= experience_multiplier

    if age >= 65:
        weight *= 0.8
    elif age >= 50:
        weight *= 0.9

    weight = round(weight * 2) / 2

    return weight
