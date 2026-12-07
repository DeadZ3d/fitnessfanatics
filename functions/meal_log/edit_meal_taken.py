from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from database.database import SessionLocal
from database.models import MealLog, MealPlan, Meals
from functions.meal_log.validate_food_submit import get_submitted_foods
from functions.meal_log.validate_planned_meal import validate_planned_meal


def edit_meal(user_id, form):

    # Retrieve and validate the selected date
    try:
        selected_date = date.fromisoformat(form.get('date') or '')

        # Retrieve the submitted meal plan, meal, and log IDs
        meal_plan_id = int(form.get('meal_plan_id') or '')
        meal_id = int(form.get('meal_id') or '')
        meal_log_id = int(form.get('meal_log_id') or '')
        food_count = int(form.get('food_count') or '')

    except (ValueError, TypeError):
        raise ValueError('Invalid meal submission.')

    with SessionLocal.begin() as session:

        # Retrieve the user's meal plan and its meals
        meal_plan = session.scalar(
            select(MealPlan)
            .where(
                MealPlan.meal_plan_id == meal_plan_id,
                MealPlan.user_id == user_id
            )
            .options(
                selectinload(MealPlan.meals)
                .selectinload(Meals.items)
            )
        )

        # Validate the selected planned meal
        planned_meal = validate_planned_meal(meal_plan, meal_id)

        # Retrieve the meal log belonging to the logged-in user
        meal_log = session.scalar(
            select(MealLog)
            .where(
                MealLog.meal_log_id == meal_log_id,
                MealLog.user_id == user_id
            )
            .options(
                selectinload(MealLog.food_items)
            )
        )

        if meal_log is None:
            raise ValueError('Meal log not found.')

        # Make sure the submitted date matches the saved meal
        if meal_log.date_taken != selected_date:
            raise ValueError('Invalid meal date.')

        # Make sure this is the correct-planned meal
        if meal_log.meal_number != planned_meal.meal_number:
            raise ValueError('Invalid meal selected.')

        # Retrieve the logged foods
        logged_foods = {
            food.food_eaten_id: food
            for food in meal_log.food_items
        }

        # Check that the submitted food count matches
        if food_count != len(logged_foods):
            raise ValueError('Invalid food submission.')

        # Validate the submitted foods and quantities
        submitted_foods = get_submitted_foods(
            form,
            food_count,
            logged_foods,
            'food_eaten_id'
        )

        # Update the existing logged food quantities
        for food in submitted_foods:
            logged_foods[food['food_id']].quantity = food['quantity']

    return selected_date