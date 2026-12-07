
from datetime import date, timedelta

import blueprints.workout.training_program_setup as training_setup_module
from database.models import (
    Exercises,
    Goal,
    TrainingProgram,
    User,
    WorkoutPlan,
    WorkoutPlanExercises,
)


def create_test_user(session):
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
    return user


def create_test_program(session, user_id, frequency=2):
    today = date.today()

    goal = Goal(
        user_id=user_id,
        goal_type='Muscle Gain',
        target_value=1,
        start_value=1,
        start_date=today,
        deadline=today + timedelta(days=90)
    )
    session.add(goal)
    session.flush()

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
        user_id=user_id,
        goal_id=goal.goal_id
    )
    session.add(program)
    session.flush()

    return program


def create_test_exercise(session):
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
    return exercise


def add_complete_workout_plan(session, program_id, exercise_id, day):
    plan = WorkoutPlan(
        workout_plan_name=f'Day {day}',
        workout_plan_description=f'Test workout day {day}',
        day=day,
        program_id=program_id
    )
    session.add(plan)
    session.flush()

    plan_exercise = WorkoutPlanExercises(
        exercise_order=1,
        set_target=3,
        rep_target=10,
        weight_target=0,
        exercise_id=exercise_id,
        workout_plan_id=plan.workout_plan_id
    )
    session.add(plan_exercise)

    return plan


def fake_generate_workout_plan(
    session,
    program_id,
    experience,
    frequency,
    existing_plan_names=None
):
    existing_plan_names = existing_plan_names or []

    exercise = create_test_exercise(session)

    for day in range(1, frequency + 1):
        plan_name = f'Day {day}'

        if plan_name in existing_plan_names:
            continue

        add_complete_workout_plan(
            session=session,
            program_id=program_id,
            exercise_id=exercise.exercise_id,
            day=day
        )


def test_create_new_training_setup(test_session):
    original_generator = training_setup_module.generate_workout_plan
    training_setup_module.generate_workout_plan = fake_generate_workout_plan

    try:
        with test_session.begin() as session:
            user = create_test_user(session)
            user_id = user.user_id

        program_id = training_setup_module.create_training_setup(
            user_id=user_id,
            goal='Muscle Gain',
            experience='Beginner',
            frequency=2,
            duration=30,
            time_of_day='morning',
            food_preferences='none'
        )

        with test_session() as session:
            program = session.get(TrainingProgram, program_id)

            assert program is not None
            assert program.user_id == user_id
            assert program.frequency == 2

            assert session.query(Goal).count() == 1
            assert session.query(WorkoutPlan).count() == 2
            assert session.query(WorkoutPlanExercises).count() == 2

    finally:
        training_setup_module.generate_workout_plan = original_generator


def test_complete_existing_setup_is_not_duplicated(test_session):
    original_generator = training_setup_module.generate_workout_plan

    def generator_should_not_run(**kwargs):
        raise AssertionError('Generator should not run for a complete setup.')

    training_setup_module.generate_workout_plan = generator_should_not_run

    try:
        with test_session.begin() as session:
            user = create_test_user(session)
            program = create_test_program(session, user.user_id)
            exercise = create_test_exercise(session)

            for day in range(1, 3):
                add_complete_workout_plan(
                    session,
                    program.program_id,
                    exercise.exercise_id,
                    day
                )

            user_id = user.user_id
            original_program_id = program.program_id

        result = training_setup_module.create_training_setup(
            user_id=user_id,
            goal='Losing Weight',
            experience='Beginner',
            frequency=2,
            duration=30,
            time_of_day='morning',
            food_preferences='none'
        )

        assert result == original_program_id

        with test_session() as session:
            assert session.query(TrainingProgram).count() == 1
            assert session.query(Goal).count() == 1
            assert session.query(WorkoutPlan).count() == 2

    finally:
        training_setup_module.generate_workout_plan = original_generator


def test_failed_generation_rolls_back_new_setup(test_session):
    original_generator = training_setup_module.generate_workout_plan

    def failing_generator(**kwargs):
        raise ValueError('Test generation failure.')

    training_setup_module.generate_workout_plan = failing_generator

    try:
        with test_session.begin() as session:
            user = create_test_user(session)
            user_id = user.user_id

        try:
            training_setup_module.create_training_setup(
                user_id=user_id,
                goal='Muscle Gain',
                experience='Beginner',
                frequency=2,
                duration=30,
                time_of_day='morning',
                food_preferences='none'
            )
            assert False, 'Expected generation to fail.'

        except ValueError as error:
            assert str(error) == 'Test generation failure.'

        with test_session() as session:
            assert session.query(Goal).count() == 0
            assert session.query(TrainingProgram).count() == 0
            assert session.query(WorkoutPlan).count() == 0

    finally:
        training_setup_module.generate_workout_plan = original_generator


def test_incomplete_setup_is_rebuilt(test_session):
    original_generator = training_setup_module.generate_workout_plan
    training_setup_module.generate_workout_plan = fake_generate_workout_plan

    try:
        with test_session.begin() as session:
            user = create_test_user(session)
            program = create_test_program(session, user.user_id)

            # Create an incomplete plan with no exercises.
            old_plan = WorkoutPlan(
                workout_plan_name='Incomplete Day',
                workout_plan_description='Incomplete workout',
                day=1,
                program_id=program.program_id
            )
            session.add(old_plan)
            session.flush()

            user_id = user.user_id
            program_id = program.program_id

        result = training_setup_module.create_training_setup(
            user_id=user_id,
            goal='Muscle Gain',
            experience='Beginner',
            frequency=2,
            duration=30,
            time_of_day='morning',
            food_preferences='none'
        )

        assert result == program_id

        with test_session() as session:
            assert session.query(TrainingProgram).count() == 1
            assert session.query(Goal).count() == 1
            assert session.query(WorkoutPlan).count() == 2
            assert session.query(WorkoutPlanExercises).count() == 2
            assert session.query(WorkoutPlan).filter_by(
                workout_plan_name='Incomplete Day'
            ).first() is None

    finally:
        training_setup_module.generate_workout_plan = original_generator
