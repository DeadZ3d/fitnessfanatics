def validate_planned_meal(meal_plan, meal_id):
    if meal_plan is None:
        raise ValueError('Invalid meal plan.')

    planned_meal = next(
        (
            meal for meal in meal_plan.meals
            if meal.meal_id == meal_id
        ),
        None
    )

    if planned_meal is None:
        raise ValueError('Invalid meal selected.')

    return planned_meal