from datetime import date, timedelta

from database.models import Goal


# Creates a new goal
def goal_selected(session, user_id, selected_goal):

    new_goal = Goal(
        user_id=user_id,
        goal_type=selected_goal,
        target_value=1,
        start_value=1,
        start_date=date.today(),
        deadline=date.today() + timedelta(days=90)
    )

    session.add(new_goal)
    session.flush()

    return new_goal.goal_id
