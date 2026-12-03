from datetime import date, timedelta

import pytest

import functions.workout_generator.generate_workout_plan as generator_module

from database.models import (
    User,
    Goal,
    TrainingProgram,
    WorkoutPlan,
    Exercises
)


@pytest.mark.parametrize(
    ('frequency', 'expected_days'),
    [
        (2, ['Upper Body', 'Lower Body']),
        (3, ['Lower Body A', 'Upper Body', 'Lower Body B']),
        (4, ['Lower Body A', 'Upper Body A', 'Lower Body B', 'Upper Body B']),
        (5, ['Chest', 'Back', 'Legs', 'Arms', 'Shoulders'])
    ]
)
def test_workout_generator_creates_correct_days(
    test_session,
    frequency,
    expected_days
):
    # Save the original functions so they can be restored.
    original_exercises_generator = generator_module.exercises_generator
    original_get_targets = generator_module.get_exercise_targets
    original_get_weight = generator_module.get_starting_weight

    try:
        with test_session.begin() as session:

            today = date.today()

            # Create test user.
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

            # Create test goal.
            goal = Goal(
                user_id=user.user_id,
                goal_type='Muscle Gain',
                target_value=1,
                start_value=1,
                start_date=today,
                deadline=today + timedelta(days=90)
            )
            session.add(goal)
            session.flush()

            # Create training program.
            program = TrainingProgram(
                program_name='Test Program',
                program_description='Test training program',
                start_date=today,
                end_date=today + timedelta(days=90),
                experience='Beginner',
                frequency=frequency,
                duration=30,
                time_of_day='morning',
                food_preferences='none',
                user_id=user.user_id,
                goal_id=goal.goal_id
            )
            session.add(program)
            session.flush()

            program_id = program.program_id

            # Create one test exercise.
            exercise = Exercises(
                exercise_name='Test Press',
                muscle_group='Chest',
                exercise_description='Test exercise',
                equipment='Dumbbells',
                experience='Beginner',
                exercise_type='Press'
            )
            session.add(exercise)
            session.flush()

            # Mock exercise selection so the test focuses
            # on the workout split and number of days.
            generator_module.exercises_generator = (
                lambda **kwargs: [exercise]
            )

            generator_module.get_exercise_targets = (
                lambda **kwargs: {
                    'set_target': 3,
                    'rep_target': 10
                }
            )

            generator_module.get_starting_weight = (
                lambda **kwargs: 0
            )

            # Run the actual workout generator.
            generator_module.generate_workout_plan(
                session=session,
                program_id=program_id,
                experience='Beginner',
                frequency=frequency
            )

            # Retrieve the generated workout plans.
            plans = (
                session.query(WorkoutPlan)
                .filter_by(program_id=program_id)
                .order_by(WorkoutPlan.day)
                .all()
            )

            actual_days = [
                plan.workout_plan_name
                for plan in plans
            ]

            assert len(plans) == frequency
            assert actual_days == expected_days

            # Every generated plan should contain an exercise.
            for plan in plans:
                assert len(plan.exercises) > 0

    finally:
        # Restore the original functions.
        generator_module.exercises_generator = original_exercises_generator
        generator_module.get_exercise_targets = original_get_targets
        generator_module.get_starting_weight = original_get_weight