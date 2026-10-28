import random

MUSCLE_GROUPS = ['Chest', 'Back', 'Legs', 'Shoulders', 'Arms', 'Core']
EQUIPMENT = ['Full Gym', 'Dumbbells', 'Bodyweight']
GOALS = ['Weight Loss', 'Muscle Gain', 'Maintenance']
EXPERIENCE = ['Beginner', 'Intermediate', 'Advanced']
SESSION_LENGTHS = [20, 30, 45, 60]

EXERCISES = {
    'Chest': {
        'Full Gym': ['Barbell Bench Press', 'Incline Bench Press', 'Machine Chest Press', 'Cable Fly', 'Dips'],
        'Dumbbells': ['Dumbbell Bench Press', 'Incline Dumbbell Press', 'Dumbbell Fly', 'Floor Press', 'Push-Up'],
        'Bodyweight': ['Push-Up', 'Incline Push-Up', 'Decline Push-Up', 'Wide Push-Up', 'Chair Dips'],
    },
    'Back': {
        'Full Gym': ['Lat Pulldown', 'Seated Cable Row', 'Barbell Row', 'Assisted Pull-Up', 'Face Pull'],
        'Dumbbells': ['One-Arm Dumbbell Row', 'Bent-Over Dumbbell Row', 'Renegade Row', 'Dumbbell Pullover', 'Rear Delt Fly'],
        'Bodyweight': ['Inverted Row', 'Superman', 'Towel Row', 'Bird Dog', 'Reverse Snow Angel'],
    },
    'Legs': {
        'Full Gym': ['Back Squat', 'Leg Press', 'Romanian Deadlift', 'Leg Curl', 'Calf Raise'],
        'Dumbbells': ['Goblet Squat', 'Dumbbell Romanian Deadlift', 'Dumbbell Lunge', 'Step-Up', 'Dumbbell Calf Raise'],
        'Bodyweight': ['Bodyweight Squat', 'Reverse Lunge', 'Glute Bridge', 'Wall Sit', 'Calf Raise'],
    },
    'Shoulders': {
        'Full Gym': ['Overhead Press', 'Machine Shoulder Press', 'Cable Lateral Raise', 'Face Pull', 'Upright Row'],
        'Dumbbells': ['Dumbbell Shoulder Press', 'Arnold Press', 'Lateral Raise', 'Front Raise', 'Rear Delt Fly'],
        'Bodyweight': ['Pike Push-Up', 'Plank Shoulder Tap', 'Arm Circles', 'Bear Crawl', 'Wall Walk'],
    },
    'Arms': {
        'Full Gym': ['EZ-Bar Curl', 'Cable Curl', 'Triceps Pushdown', 'Preacher Curl', 'Close-Grip Bench Press'],
        'Dumbbells': ['Dumbbell Curl', 'Hammer Curl', 'Overhead Triceps Extension', 'Skull Crusher', 'Triceps Kickback'],
        'Bodyweight': ['Diamond Push-Up', 'Chair Dips', 'Towel Curl', 'Close-Grip Push-Up', 'Plank Up-Down'],
    },
    'Core': {
        'Full Gym': ['Cable Crunch', 'Hanging Knee Raise', 'Ab Wheel Rollout', 'Pallof Press', 'Decline Sit-Up'],
        'Dumbbells': ['Russian Twist', 'Weighted Crunch', 'Suitcase Carry', 'Dumbbell Side Bend', 'Weighted Dead Bug'],
        'Bodyweight': ['Plank', 'Dead Bug', 'Side Plank', 'Bicycle Crunch', 'Mountain Climber'],
    },
}

# goal: (sets, reps, rest)
SCHEMES = {
    'Weight Loss': (3, '12-15', '45 sec'),
    'Muscle Gain': (4, '8-10', '90 sec'),
    'Maintenance': (3, '10-12', '60 sec'),
}

# minutes: how many exercises
EXERCISE_COUNT = {20: 3, 30: 4, 45: 5, 60: 5}


def generate_workout(group, equipment, goal, experience, minutes):
    sets, reps, rest = SCHEMES.get(goal, SCHEMES['Maintenance'])

    if experience == 'Beginner':
        sets = sets - 1
    elif experience == 'Advanced':
        sets = sets + 1

    options = EXERCISES.get(group, EXERCISES['Chest']).get(equipment, [])
    count = EXERCISE_COUNT.get(minutes, 4)
    chosen = random.sample(options, min(count, len(options)))

    workout = []
    for name in chosen:
        workout.append({'name': name, 'sets': sets, 'reps': reps, 'rest': rest})
    return workout
