from database.models import WorkoutProgression

# Checks for exercises progression
def generate_exercises_progression(
        session,
        workout_plan_exercises_id,
        start_set,
        start_rep,
        start_weight
):

        current_reps = start_rep
        current_weights = start_weight

        # Assuming for the time being that
        # the user will have a 12week training program.
        for week in range(1, 13):

            progression = WorkoutProgression(
                workout_plan_exercises_id = workout_plan_exercises_id,
                week_num = week,
                set_target = start_set,
                rep_target = current_reps,
                weight_target = current_weights
            )

            session.add(progression)

            # Everytime he completes a 12 rep for an
            # exercise reset it to 8 reps and increase the weight
            if current_reps == 12:
                current_reps = 8
                current_weights += 10
            else:
                current_reps += 2

