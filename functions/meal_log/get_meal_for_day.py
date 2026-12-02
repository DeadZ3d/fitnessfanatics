from datetime import timedelta
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from database.database import SessionLocal
from database.models import (
    MealPlan,
    Meals,
    MealPlanItems,
    MealLog,
    FoodItemLog
)


def get_meals_for_date(user_id, selected_date):

    with SessionLocal() as session:

        # Find the Monday of the selected date's week
        week_start = selected_date - timedelta(
            days=selected_date.weekday()
        )

        # Retrieve the meal plan for that exact week
        meal_plan = session.scalar(
            select(MealPlan)
            .where(
                MealPlan.user_id == user_id,
                MealPlan.week_start == week_start
            )
            .options(
                selectinload(MealPlan.meals)
                .selectinload(Meals.items)
                .selectinload(MealPlanItems.food_item)
            )
        )

        if meal_plan is None:
            return []

        # Calculate which day of the meal plan was selected
        day_index = (selected_date - meal_plan.week_start).days

        # Retrieve the meals planned for this day
        planned_meals = session.scalars(
            select(Meals)
            .where(
                Meals.meal_plan_id == meal_plan.meal_plan_id,
                Meals.day_index == day_index
            )
            .order_by(Meals.meal_number)
            .options(
                selectinload(Meals.items)
                .selectinload(MealPlanItems.food_item)
            )
        ).all()

        if not planned_meals:
            return []

        # Retrieve any meal logs for the selected date
        meal_logs = session.scalars(
            select(MealLog)
            .where(
                MealLog.user_id == user_id,
                MealLog.date_taken == selected_date
            )
            .options(
                selectinload(MealLog.food_items)
                .selectinload(FoodItemLog.food_item)
            )
        ).all()

        # Organize existing logs by meal number
        logged_meals = {
            log.meal_number: log
            for log in meal_logs
        }

        meals = []

        for planned_meal in planned_meals:

            existing_log = logged_meals.get(
                planned_meal.meal_number
            )

            # If the meal has already been logged,
            # display the actual logged foods and quantities
            if existing_log:

                foods = [
                    {
                        'food_eaten_id': food_log.food_eaten_id,
                        'food_item_id': food_log.food_item_id,
                        'food_name': (
                            food_log.food_item.food_item_name
                            if food_log.food_item is not None
                            else 'Unknown food'
                        ),
                        'quantity': food_log.quantity
                    }
                    for food_log in existing_log.food_items
                ]

                meals.append({
                    'is_logged': True,
                    'meal_log_id': existing_log.meal_log_id,
                    'meal_id': planned_meal.meal_id,
                    'meal_number': planned_meal.meal_number,
                    'meal_name': planned_meal.meal_name,
                    'foods': foods
                })

            # Otherwise, display the planned foods and quantities
            else:

                foods = [
                    {
                        'food_item_id': item.food_item_id,
                        'food_name': (
                            item.food_item.food_item_name
                            if item.food_item
                            else item.food_label
                        ),
                        'quantity': item.quantity
                    }
                    for item in planned_meal.items
                ]

                meals.append({
                    'is_logged': False,
                    'meal_id': planned_meal.meal_id,
                    'meal_number': planned_meal.meal_number,
                    'meal_name': planned_meal.meal_name,
                    'foods': foods
                })

        return meals
