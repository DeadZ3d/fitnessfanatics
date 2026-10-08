''' 
Fitness Fanatics Helper Functions 

These are basic Python functions with no Flask or database code, so they can be imported within application.py and tested on their own. 

Units: Weight in kilograms, height in centimeters
'''

# GOALS
 
WEIGHT_LOSS = "weight_loss"
MUSCLE_GAIN = "muscle_gain"
OVERALL_FITNESS = "overall_fitness"
 
GOALS = {
    WEIGHT_LOSS: "Weight Loss",
    MUSCLE_GAIN: "Muscle Gain",
    OVERALL_FITNESS: "Overall Fitness / Wellness",
}
 
# Calories added to (or removed from) maintenance for each goal
GOAL_CALORIE_ADJUSTMENT = {
    WEIGHT_LOSS: -500,      # deficit
    MUSCLE_GAIN: 300,       # surplus
    OVERALL_FITNESS: 0,     # maintenance
}
 
ACTIVITY_MULTIPLIERS = {
    "sedentary": 1.2,
    "light": 1.375,
    "moderate": 1.55,
    "active": 1.725,
}
 
 
def get_goal_choices():
    """Return goals as (value, label) pairs, ready for a WTForms SelectField."""
    return list(GOALS.items())
 
 
def validate_goal(goal):
    """Return True if the goal is one of the supported goals."""
    return goal in GOALS
 
 
def get_goal_label(goal):
    """Return the display name of a goal, e.g. 'weight_loss' -> 'Weight Loss'."""
    if not validate_goal(goal):
        raise ValueError(f"Invalid goal: {goal}")
    return GOALS[goal]


