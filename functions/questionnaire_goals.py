"""Turns the setup questionnaire answers into the values the workout and
meal pages use (the same ones Profile & Goals sets).

The questionnaire and those pages use slightly different names, for example
"Losing Weight" vs "Weight Loss" and "beginner" vs "Beginner", so they are
translated here.
"""
from functions.workout_defaults import EXPERIENCE, GOALS, SESSION_LENGTHS

GOAL_NAMES = {
    'Losing Weight': 'Weight Loss',
    'Muscle Gain': 'Muscle Gain',
    'Maintaining': 'Maintenance',
}


def planner_goals(goal_type, experience=None, minutes=None):
    """Returns only the values that could be matched, for example
    {'goal': 'Weight Loss', 'experience': 'Advanced', 'minutes': 30}."""
    values = {}

    goal = GOAL_NAMES.get(goal_type, goal_type)
    if goal in GOALS:
        values['goal'] = goal

    level = str(experience or '').strip().capitalize()
    if level in EXPERIENCE:
        values['experience'] = level

    try:
        wanted = int(minutes)
    except (TypeError, ValueError):
        wanted = None
    if wanted:
        # Closest session length offered by the workout page; a tie goes to the longer one.
        values['minutes'] = min(SESSION_LENGTHS, key=lambda m: (abs(m - wanted), -m))

    return values
