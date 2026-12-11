from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from database.database import SessionLocal
from database.models import FoodItemLog, MealLog, MealPlan, Meals
from functions.meal_log.validate_food_submit import get_submitted_foods
from functions.meal_log.validate_planned_meal import validate_planned_meal


def save_meal(user_id, form):
    print('DATE:', form.get('date'))
    print('MEAL PLAN ID:', form.get('meal_plan_id'))
    print('MEAL ID:', form.get('meal_id'))
    print('FOOD COUNT:', form.get('food_count'))
    # Retrieve and validate the submitted information
    try:
        selected_date = date.fromisoformat(form.get('date') or '')
        meal_plan_id = int(form.get('meal_plan_id') or '')
        meal_id = int(form.get('meal_id') or '')
        food_count = int(form.get('food_count') or '')

    except (ValueError, TypeError):
        raise ValueError('Invalid meal submission.')

    if food_count <= 0:
        raise ValueError('Please select at least one food.')

    with SessionLocal.begin() as session:

        # Retrieve the user's meal plan and its meals and foods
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

        # Validate the selected meal
        planned_meal = validate_planned_meal(meal_plan, meal_id)

        # Check whether a meal log already exists
        existing_log = session.scalar(
            select(MealLog)
            .where(
                MealLog.user_id == user_id,
                MealLog.date_taken == selected_date,
                MealLog.meal_number == planned_meal.meal_number
            )
        )

        if existing_log:
            raise ValueError(
                'You have already logged this meal for this date.'
            )

        # Prepare the submitted foods
        planned_foods = {
            item.food_item_id: item
            for item in planned_meal.items
        }

        submitted_foods = get_submitted_foods(
            form,
            food_count,
            planned_foods,
            'food_item_id'
        )

        # Create the meal log
        meal_log = MealLog(
            meal_number=planned_meal.meal_number,
            date_taken=selected_date,
            user_id=user_id
        )

        session.add(meal_log)
        session.flush()

        # Create a log entry for each food
        for food in submitted_foods:

            food_log = FoodItemLog(
                meal_log_id=meal_log.meal_log_id,
                food_item_id=food['food_id'],
                quantity=food['quantity']
            )

            session.add(food_log)

    return selected_date
