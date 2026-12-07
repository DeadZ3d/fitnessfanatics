from sqlalchemy import select

from database.database import SessionLocal
from database.models import Exercises


def classify_exercise(exercise):
    name = exercise.exercise_name.lower()
    muscle = exercise.muscle_group.lower()

    # Chest Exercises
    if muscle == "chest":
        if "fly" in name:
            return "Fly"
        if "pullover" in name:
            return "Pullover"
        if "dip" in name:
            return "Dip"
        if "press" in name or "push up" in name:
            return "Press"

    # Back Exercises
    if muscle == "back":
        if "pulldown" in name:
            return "Pull down"
        if "chin-up" in name or "pull-up" in name:
            return "Vertical Pull"
        if "pullover" in name:
            return "Pullover"
        if "deadlift" in name:
            return "Deadlift"
        if "row" in name:
            return "Row"
        if "pullover" in name or "pull over" in name:
            return "Pullover"
        if "shrug" in name:
            return "Shrug"

    # Shoulders Exercises
    if muscle in ["front delt", "side delt", "rear delt"]:
        if "press" in name:
            return "Press"
        if "raise" in name:
            return "Raise"
        if "row" in name:
            return "Row"

    # Arms Exercises
    if muscle == "biceps":
        return "Curl"

    if muscle == "triceps":
        if "dip" in name:
            return "Dip"
        if "bench press" in name or "push-up" in name:
            return "Press"
        return "Extension"

    # Core Exercises
    if muscle == "abs":
        return "Core"

    # Glutes Exercises
    if muscle == "glutes":
        if "lunge" in name:
            return "Lunge"
        if "hip thrust" in name or "hyperextension" in name:
            return "Hinge"
        return "Isolation"

    # Hips Exercises
    if muscle == "hip":
        if "abduction" in name:
            return "Abduction"
        if "flexion" in name or "leg raise" in name:
            return "Flexion"
        return "Isolation"

    # Quads Exercises
    if muscle == "quads":
        if "split squat" in name or "lunge" in name:
            return "Lunge"
        if "squat" in name:
            return "Squat"
        if "lunge" in name:
            return "Lunge"
        if "leg press" in name:
            return "Press"
        if "leg extension" in name:
            return "Extension"
        if "step" in name:
            return "Step"

    # Hamstrings Exercises
    if muscle == "hamstrings":
        if "curl" in name:
            return "Curl"
        if "squat" in name:
            return "Squat"
        if "lunge" in name:
            return "Lunge"
        return "Hinge"

    # Calves Exercises
    if muscle == "calf":
        return "Raise"

    return "Other"


# Updating the exercises table with the new column

with SessionLocal() as session:
    exercises = session.scalars(
        select(Exercises)
    ).all()

    for exercise in exercises:
        exercise.exercise_type = classify_exercise(exercise)

    session.commit()