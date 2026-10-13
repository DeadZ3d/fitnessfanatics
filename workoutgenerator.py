"""Workout generator: picks exercises for a muscle group and sets the sets, reps and rest
based on the user's goal and experience. Plain Python, no database."""
import random

MUSCLE_GROUPS = ["Chest", "Back", "Legs", "Shoulders", "Arms", "Core", "Full Body"]
EQUIPMENT = ["Full Gym", "Dumbbells", "Bodyweight"]
GOALS = ["Weight Loss", "Muscle Gain", "Maintenance"]
EXPERIENCE = ["Beginner", "Intermediate", "Advanced"]
SESSION_LENGTHS = [20, 30, 45, 60]

# muscle group -> equipment -> exercises
EXERCISES = {
    "Chest": {
        "Full Gym": ["Barbell Bench Press", "Incline Dumbbell Press", "Machine Chest Press", "Cable Fly", "Dips", "Pec Deck"],
        "Dumbbells": ["Dumbbell Bench Press", "Incline Dumbbell Press", "Dumbbell Fly", "Dumbbell Floor Press", "Squeeze Press", "Push-Up"],
        "Bodyweight": ["Push-Up", "Incline Push-Up", "Decline Push-Up", "Wide Push-Up", "Diamond Push-Up", "Chair Dips"],
    },
    "Back": {
        "Full Gym": ["Lat Pulldown", "Seated Cable Row", "Barbell Row", "Assisted Pull-Up", "Face Pull", "Straight-Arm Pulldown"],
        "Dumbbells": ["One-Arm Dumbbell Row", "Bent-Over Dumbbell Row", "Renegade Row", "Dumbbell Pullover", "Rear Delt Fly", "Dumbbell Shrug"],
        "Bodyweight": ["Inverted Row (under a sturdy table)", "Superman", "Towel Row", "Prone Y-T-W Raise", "Bird Dog", "Reverse Snow Angel"],
    },
    "Legs": {
        "Full Gym": ["Barbell Back Squat", "Leg Press", "Romanian Deadlift", "Leg Curl", "Leg Extension", "Standing Calf Raise"],
        "Dumbbells": ["Goblet Squat", "Dumbbell Romanian Deadlift", "Dumbbell Reverse Lunge", "Dumbbell Step-Up", "Bulgarian Split Squat", "Dumbbell Calf Raise"],
        "Bodyweight": ["Bodyweight Squat", "Reverse Lunge", "Glute Bridge", "Wall Sit", "Step-Up", "Single-Leg Calf Raise"],
    },
    "Shoulders": {
        "Full Gym": ["Overhead Press", "Machine Shoulder Press", "Cable Lateral Raise", "Face Pull", "Rear Delt Machine", "Upright Row"],
        "Dumbbells": ["Dumbbell Shoulder Press", "Arnold Press", "Lateral Raise", "Front Raise", "Rear Delt Fly", "Dumbbell Shrug"],
        "Bodyweight": ["Pike Push-Up", "Plank Shoulder Tap", "Wall Walk", "Arm Circles", "Bear Crawl", "Prone Y-T-W Raise"],
    },
    "Arms": {
        "Full Gym": ["EZ-Bar Curl", "Cable Curl", "Triceps Pushdown", "Overhead Cable Extension", "Preacher Curl", "Close-Grip Bench Press"],
        "Dumbbells": ["Dumbbell Curl", "Hammer Curl", "Overhead Dumbbell Extension", "Dumbbell Skull Crusher", "Concentration Curl", "Dumbbell Kickback"],
        "Bodyweight": ["Diamond Push-Up", "Chair Dips", "Towel Curl", "Close-Grip Push-Up", "Backpack Curl", "Plank Up-Down"],
    },
    "Core": {
        "Full Gym": ["Cable Crunch", "Hanging Knee Raise", "Ab Wheel Rollout", "Pallof Press", "Decline Sit-Up", "Cable Woodchop"],
        "Dumbbells": ["Russian Twist", "Weighted Dead Bug", "Suitcase Carry", "Dumbbell Side Bend", "Weighted Crunch", "Plank Drag"],
        "Bodyweight": ["Plank", "Dead Bug", "Side Plank", "Bicycle Crunch", "Mountain Climber", "Leg Raise"],
    },
}

# Exercises done for time instead of reps
TIMED = {"Plank", "Side Plank", "Wall Sit", "Suitcase Carry", "Wall Walk", "Bear Crawl", "Arm Circles", "Mountain Climber"}

# goal (sets, reps, rest in seconds)
SCHEMES = {
    "Weight Loss": (3, "12-15", 45),
    "Muscle Gain": (4, "8-10", 90),
    "Maintenance": (3, "10-12", 60),
}

# minutes (number of exercises)
EXERCISE_COUNT = {20: 3, 30: 4, 45: 5, 60: 6}

# workouts per week (which muscle group to train each day)
WEEKLY_SPLITS = {
    2: ["Full Body", "Full Body"],
    3: ["Chest", "Back", "Legs"],
    4: ["Chest", "Back", "Legs", "Shoulders"],
    5: ["Chest", "Back", "Legs", "Shoulders", "Arms"],
    6: ["Chest", "Back", "Legs", "Shoulders", "Arms", "Full Body"],
}


def weekly_split(days_per_week):
    return WEEKLY_SPLITS.get(days_per_week, WEEKLY_SPLITS[3])


def pick_exercises(group, equipment, count, rng):
    if group == "Full Body":
        # one exercise from each area, biggest muscles first
        order = ["Legs", "Chest", "Back", "Shoulders", "Core", "Arms"]
        return [rng.choice(EXERCISES[g][equipment]) for g in order[:count]]
    options = EXERCISES[group][equipment]
    return rng.sample(options, min(count, len(options)))


def generate_workout(group, equipment, goal, experience, minutes, seed=None):
    """Return a list of exercises, each a dict with name, sets, reps and rest."""
    rng = random.Random(seed)
    group = group if group in MUSCLE_GROUPS else "Full Body"
    equipment = equipment if equipment in EQUIPMENT else "Dumbbells"
    sets, reps, rest = SCHEMES.get(goal, SCHEMES["Maintenance"])

    if experience == "Beginner":
        sets = max(2, sets - 1)
    elif experience == "Advanced":
        sets += 1

    workout = []
    for name in pick_exercises(group, equipment, EXERCISE_COUNT.get(minutes, 4), rng):
        workout.append({
            "name": name,
            "sets": sets,
            "reps": "30-45 sec" if name in TIMED else reps,
            "rest": f"{rest} sec",
        })

    if goal == "Weight Loss" and minutes >= 30:
        workout.append({"name": "Cardio finisher (bike, rower or brisk walk)", "sets": 1, "reps": "10 min", "rest": "-"})
    return workout
