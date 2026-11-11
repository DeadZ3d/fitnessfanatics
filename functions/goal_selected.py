from datetime import timedelta, date

from database.database import SessionLocal
from database.models import Goal

# Adding a new record in goal table
def goal_selected(user_id, selected_goal):

    with SessionLocal() as session:
        new_goal = Goal(
            user_id = user_id,
            goal_type = selected_goal,
            target_value= 1,
            start_value= 1,
            start_date=date.today(),
            deadline=date.today() + timedelta(days=90),
        )

        session.add(new_goal)
        session.flush()

        goal_id = new_goal.goal_id

        session.commit()

        return goal_id