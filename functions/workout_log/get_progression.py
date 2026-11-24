
from datetime import date

def get_progression(start_date, selected_date):

    if selected_date < start_date:
        return None

    days_since_start = (selected_date - start_date).days

    progression_week = (days_since_start // 7) + 1

    return min(progression_week, 12)
