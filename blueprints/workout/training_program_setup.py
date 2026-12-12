from sqlalchemy import delete, select
from sqlalchemy.orm import selectinload

from database.database import SessionLocal
from database.models import (
    TrainingProgram,
    WorkoutPlan,
    WorkoutPlanExercises,
    WorkoutProgression,
)
from functions.goal_selected import goal_selected
from functions.workout_generator.generate_workout_plan import generate_workout_plan
from functions.workout_generator.make_training_program import make_training_program


def create_training_setup(
    user_id,
    goal,
    experience,
    frequency,
    duration,
    time_of_day,
    food_preferences
):

    with SessionLocal.begin() as session:

        # Find the user's recent training program

        existing_program = session.scalar(
            select(TrainingProgram)
            .where(TrainingProgram.user_id == user_id)
            .order_by(TrainingProgram.program_id.desc())
            .options(
                selectinload(TrainingProgram.workout_plan)
                .selectinload(WorkoutPlan.exercises),
                selectinload(TrainingProgram.workout_plan)
                .selectinload(WorkoutPlan.workout_logs)
            )
        )
        existing_plan_names = []
        
        if existing_program:
            # Update the existing training program.
            existing_program.experience = experience
            existing_program.duration = duration
            existing_program.time_of_day = time_of_day
            existing_program.food_preferences = food_preferences
            program_id = existing_program.program_id
            experience = existing_program.experience
            frequency = existing_program.frequency

            # Check if the existing program is complete
            plans_complete = (
                len(existing_program.workout_plan) == frequency
                and all(plan.exercises for plan in existing_program.workout_plan)
            )

            if plans_complete:
                return program_id

            logged_plans = [
                plan for plan in existing_program.workout_plan
                if plan.workout_logs
            ]

            # A logged workout plan without exercises
            if any(not plan.exercises for plan in logged_plans):
                raise ValueError(
                    'An existing workout plan with workout history '
                    'is incomplete and cannot be automatically rebuilt.'
                )

            # Identify plans that can be rebuilt
            plans_to_delete = [
                plan for plan in existing_program.workout_plan
                if not plan.workout_logs
            ]

            if plans_to_delete:

                plan_ids = [
                    plan.workout_plan_id for plan in plans_to_delete
                ]

                exercise_ids = select(
                    WorkoutPlanExercises.workout_plan_exercises_id
                ).where(
                    WorkoutPlanExercises.workout_plan_id.in_(plan_ids)
                )

                # Delete progression records first.
                session.execute(
                    delete(WorkoutProgression).where(
                        WorkoutProgression.workout_plan_exercises_id.in_(exercise_ids)
                    )
                )

                # Delete workout plan exercise records.
                session.execute(
                    delete(WorkoutPlanExercises).where(
                        WorkoutPlanExercises.workout_plan_id.in_(plan_ids)
                    )
                )

                # Delete the incomplete workout plans.
                for plan in plans_to_delete:
                    session.delete(plan)

                session.flush()

                # Refresh the program's workout plan collection.
                session.expire(existing_program, ['workout_plan'])

        else:

            # Create the user's goal
            goal_id = goal_selected(
                session=session,
                user_id=user_id,
                selected_goal=goal
            )

            # Create the training program
            program_id = make_training_program(
                session=session,
                user_id=user_id,
                goal_id=goal_id,
                experience=experience,
                frequency=frequency,
                duration=duration,
                time_of_day=time_of_day,
                food_preferences=food_preferences
            )

            existing_plan_names = []

        # Generate missing workout plans.
        generate_workout_plan(
            session=session,
            program_id=program_id,
            experience=experience,
            frequency=frequency,
            existing_plan_names=existing_plan_names
        )

        return program_id

