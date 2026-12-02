def get_workout_preferences(age, gender, experience, frequency):

    # Determine age group
    if age < 30:
        age_group = 'under_30'
    elif age < 50:
        age_group = '30_49'
    elif age < 65:
        age_group = '50_64'
    else:
        age_group = '65_plus'

    # Determine initial muscle-group emphasis
    if age_group in ('under_30', '30_49'):
        if gender == 'Female':
            muscle_distribution = {
                'lower_body': 0.70,
                'upper_body': 0.30
            }
        else:
            muscle_distribution = {
                'lower_body': 0.50,
                'upper_body': 0.50
            }
    else:
        muscle_distribution = {
            'lower_body': 0.50,
            'upper_body': 0.50
        }

    return {
        'age_group': age_group,
        'muscle_distribution': muscle_distribution,
        'experience': experience,
        'frequency': frequency
    }