from sqlalchemy import select
from sqlalchemy.orm import selectinload

from database.database import SessionLocal
from database.models import MealPlan, Meals


def get_planned_meal(user_id, meal_plan_id, meal_id):
    with SessionLocal() as session:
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

        return meal_plan, planned_meal