from datetime import date

import pytest

from database.models import (
    Exercises,
    Goal,
    TrainingProgram,
    User,
    WorkoutLog,
    WorkoutLogExercises,
    WorkoutPlan,
    WorkoutPlanExercises,
)
from functions.workout_log.save_workout_done import save_workout


@pytest.fixture
def workout_data(test_session):
    with test_session.begin() as session:
        user = User(
            first_name='Test',
            last_name='User',
            gender='Female',
            age=28,
            weight=65,
            height=165
        )
        session.add(user)
        session.flush()

        goal = Goal(
            goal_type='Muscle Gain',
            target_value=5,
            start_value=0,
            start_date=date(2026, 1, 1),
            deadline=date(2026, 12, 31),
            user_id=user.user_id
        )
        session.add(goal)
        session.flush()

        program = TrainingProgram(
            program_name='Test Program',
            program_description='Program for testing',
            start_date=date(2026, 1, 1),
            end_date=date(2026, 12, 31),
            status='active',
            experience='Beginner',
            frequency=3,
            duration=12,
            time_of_day='Morning',
            user_id=user.user_id,
            goal_id=goal.goal_id
        )
        session.add(program)
        session.flush()

        exercise = Exercises(
            exercise_name='Bench Press',
            muscle_group='Chest',
            exercise_description='Test exercise',
            equipment='Barbell',
            experience='Beginner',
            exercise_type='Press'
        )
        session.add(exercise)
        session.flush()

        plan = WorkoutPlan(
            workout_plan_name='Upper Body',
            workout_plan_description='Test workout plan',
            day=1,
            program_id=program.program_id
        )
        session.add(plan)
        session.flush()

        plan_exercise = WorkoutPlanExercises(
            exercise_order=1,
            set_target=3,
            rep_target=10,
            weight_target=50,
            exercise_id=exercise.exercise_id,
            workout_plan_id=plan.workout_plan_id
        )
        session.add(plan_exercise)
        session.flush()

        data = {
            'user_id': user.user_id,
            'program_id': program.program_id,
            'plan_id': plan.workout_plan_id,
            'plan_exercise_id': plan_exercise.workout_plan_exercises_id,
            'exercise_id': exercise.exercise_id
        }

    return data


def make_workout_form(data, **overrides):
    form = {
        'date': '2026-02-01',
        'workout_plan_id': str(data['plan_id']),
        'exercise_count': '1',
        'workout_plan_exercises_id_0': str(data['plan_exercise_id']),
        'sets_0': '3',
        'reps_0': '10',
        'weight_0': '50'
    }

    form.update(overrides)
    return form


def test_save_workout_success(test_session, workout_data):
    data = workout_data
    form = make_workout_form(data)

    result = save_workout(data['user_id'], form)

    assert result == date(2026, 2, 1)

    with test_session() as session:
        log = session.query(WorkoutLog).filter_by(
            user_id=data['user_id']
        ).first()

        assert log is not None
        assert log.date_taken == date(2026, 2, 1)
        assert log.status == 'completed'

        logged_exercise = session.query(WorkoutLogExercises).filter_by(
            workout_log_id=log.workout_log_id
        ).first()

        assert logged_exercise is not None
        assert logged_exercise.sets_done == 3
        assert logged_exercise.reps_done == 10
        assert logged_exercise.weight_done == 50


def test_save_workout_without_program(test_session):
    with test_session.begin() as session:
        user = User(
            first_name='Test',
            last_name='User',
            gender='Female',
            age=28,
            weight=65,
            height=165
        )
        session.add(user)
        session.flush()
        user_id = user.user_id

    form = {
        'date': '2026-02-01',
        'workout_plan_id': '1'
    }

    with pytest.raises(ValueError, match='No training program found'):
        save_workout(user_id, form)


def test_save_workout_invalid_plan(test_session, workout_data):
    data = workout_data

    form = make_workout_form(
        data,
        workout_plan_id='999'
    )

    with pytest.raises(ValueError, match='Invalid workout plan'):
        save_workout(data['user_id'], form)


def test_save_workout_duplicate_date(test_session, workout_data):
    data = workout_data

    save_workout(
        data['user_id'],
        make_workout_form(data)
    )

    with pytest.raises(
        ValueError,
        match='already logged a workout for this date'
    ):
        save_workout(
            data['user_id'],
            make_workout_form(data)
        )


def test_save_workout_invalid_exercise_count(test_session, workout_data):
    data = workout_data

    form = make_workout_form(
        data,
        exercise_count='2'
    )

    with pytest.raises(ValueError, match='Invalid exercise submission'):
        save_workout(data['user_id'], form)


def test_save_workout_exercise_not_in_plan(test_session, workout_data):
    data = workout_data

    form = make_workout_form(
        data,
        workout_plan_exercises_id_0='999'
    )

    with pytest.raises(ValueError, match='Invalid exercise submitted'):
        save_workout(data['user_id'], form)


@pytest.mark.parametrize(
    'field,value',
    [
        ('sets_0', '0'),
        ('sets_0', '-1'),
        ('reps_0', '0'),
        ('reps_0', '-1'),
        ('weight_0', '-1')
    ]
)
def test_save_workout_invalid_exercise_values(
    test_session,
    workout_data,
    field,
    value
):
    data = workout_data
    form = make_workout_form(data, **{field: value})

    with pytest.raises(
        ValueError,
        match='Please enter valid exercise values'
    ):
        save_workout(data['user_id'], form)
