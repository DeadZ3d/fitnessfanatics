from sqlalchemy import select
from sqlalchemy.orm import selectinload

from database.database import SessionLocal
from database.models import MealLog, FoodItemLog


MEAL_TYPES = {
    1: 'Breakfast',
    2: 'Lunch',
    3: 'Dinner',
    4: 'Snack'
}


def get_meal_history(user_id):

    with SessionLocal() as session:

        history = session.scalars(
            select(MealLog)
            .where(MealLog.user_id == user_id)
            .options(
                selectinload(MealLog.food_items)
                .selectinload(FoodItemLog.food_item)
            )
            .order_by(
                MealLog.date_taken.desc(),
                MealLog.meal_number
            )
        ).all()

        daily_history = {}

        for meal in history:

            calories = 0
            protein = 0
            carbs = 0
            fat = 0

            foods = []

            for food_log in meal.food_items:

                food = food_log.food_item
                quantity = food_log.quantity

                food_calories = (
                    (food.calories_per_100g or 0) * quantity / 100
                )

                food_protein = (
                    (food.protein_per_100g or 0) * quantity / 100
                )

                food_carbs = (
                    (food.carbs_per_100g or 0) * quantity / 100
                )

                food_fat = (
                    (food.fats_per_100g or 0) * quantity / 100
                )

                calories += food_calories
                protein += food_protein
                carbs += food_carbs
                fat += food_fat

                foods.append({
                    'food_name': food.food_item_name,
                    'quantity': quantity,
                    'calories': round(food_calories),
                    'protein': round(food_protein, 1),
                    'carbs': round(food_carbs, 1),
                    'fat': round(food_fat, 1)
                })

            meal_data = {
                'meal_number': meal.meal_number,
                'meal_name': MEAL_TYPES.get(
                    meal.meal_number,
                    'Other'
                ),
                'calories': round(calories),
                'protein': round(protein, 1),
                'carbs': round(carbs, 1),
                'fat': round(fat, 1),
                'foods': foods
            }

            # Create a daily entry if one does not exist
            if meal.date_taken not in daily_history:

                daily_history[meal.date_taken] = {
                    'date_taken': meal.date_taken,
                    'calories': 0,
                    'protein': 0,
                    'carbs': 0,
                    'fat': 0,
                    'meals': []
                }

            # Add the meal to its date
            day = daily_history[meal.date_taken]

            day['meals'].append(meal_data)

            # Add the meal nutrition to the daily totals
            day['calories'] += calories
            day['protein'] += protein
            day['carbs'] += carbs
            day['fat'] += fat

        # Round daily totals and return the newest dates first
        for day in daily_history.values():

            day['calories'] = round(day['calories'])
            day['protein'] = round(day['protein'], 1)
            day['carbs'] = round(day['carbs'], 1)
            day['fat'] = round(day['fat'], 1)

        return list(daily_history.values())