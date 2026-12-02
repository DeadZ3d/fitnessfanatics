from functions.questionnaire_goals import planner_goals
from functions.workoutgenerator import SESSION_LENGTHS


def test_losing_weight_goal():
    result = planner_goals('Losing Weight')

    assert result['goal'] == 'Weight Loss'


def test_muscle_gain_goal():
    result = planner_goals('Muscle Gain')

    assert result['goal'] == 'Muscle Gain'


def test_maintaining_goal():
    result = planner_goals('Maintaining')

    assert result['goal'] == 'Maintenance'


def test_experience_capitalization():
    result = planner_goals(
        'Losing Weight',
        experience='beginner'
    )

    assert result['experience'] == 'Beginner'


def test_session_length_matching():
    result = planner_goals(
        'Losing Weight',
        minutes=35
    )

    expected = min(
        SESSION_LENGTHS,
        key=lambda m: (abs(m - 35), -m)
    )

    assert result['minutes'] == expected


def test_invalid_goal_is_ignored():
    result = planner_goals('Invalid Goal')

    assert 'goal' not in result


def test_invalid_experience_is_ignored():
    result = planner_goals(
        'Losing Weight',
        experience='Expert'
    )

    assert 'experience' not in result


def test_invalid_minutes_are_ignored():
    result = planner_goals(
        'Losing Weight',
        minutes='invalid'
    )

    assert 'minutes' not in result
