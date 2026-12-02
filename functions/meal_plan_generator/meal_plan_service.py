"""Saving and loading weekly meal plans.

meal_planner.py does the math and returns plain dictionaries. This file
stores the result in the meal_plan / meals / meal_plan_items tables and turns
saved rows back into the shape the template uses.

A user has at most one plan per week. Opening the Meal Plan page:
  - shows this week's saved plan if there is one,
  - builds and saves a new one if there isn't, and
  - rebuilds it if the user changed their goal, experience or body stats
    since it was made (because the calorie target would be different).

Every function here returns plain dictionaries (not database objects), so
the results are safe to use after the database session has been closed.
"""
import secrets
from datetime import date, timedelta

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from database.database import SessionLocal
from database.models import MealPlan, MealPlanItems, Meals
from functions.meal_plan_generator.food_cache import FoodLookup
from functions.meal_plan_generator.meal_planner import (DAY_NAMES, build_week_plan, calorie_target, grocery_list,
                                                        macro_targets, week_start_for)


def targets_for(user, goals):
    """Calorie and macro targets for this user. Raises ProfileIncomplete."""
    calc = calorie_target(user.age, user.gender, user.weight, user.height,
                          goals['goal'], goals['experience'])
    macros = macro_targets(calc['target'], calc['weight_kg'], goals['goal'])
    return calc, macros


def _is_out_of_date(plan, goals, calc):
    return (plan.goal_type != goals['goal']
            or plan.experience != goals['experience']
            or plan.calorie_target != calc['target'])


def _find_plan(session, user_id, week_start):
    return session.scalar(
        select(MealPlan)
        .where(MealPlan.user_id == user_id, MealPlan.week_start == week_start)
        .options(selectinload(MealPlan.meals)
                 .selectinload(Meals.items)
                 .selectinload(MealPlanItems.food_item))
    )


def get_week_plan(user, goals, today=None):
    """This week's plan for the user, creating or refreshing it if needed.

    Returns (plan, api_error, was_rebuilt), where plan is the dictionary
    built by plan_view().
    """
    today = today or date.today()
    week_start = week_start_for(today)
    calc, macros = targets_for(user, goals)

    with SessionLocal() as session:
        plan = _find_plan(session, user.user_id, week_start)
        if plan is not None and not _is_out_of_date(plan, goals, calc):
            return plan_view(plan, today), None, False

        was_rebuilt = plan is not None
        plan, api_error = _create_plan(session, user, goals, calc, macros, week_start, replace=plan)
        return plan_view(plan, today), api_error, was_rebuilt


def regenerate_week_plan(user, goals, today=None):
    """Replace this week's plan with a fresh one. Returns (plan, api_error)."""
    today = today or date.today()
    week_start = week_start_for(today)
    calc, macros = targets_for(user, goals)

    with SessionLocal() as session:
        existing = _find_plan(session, user.user_id, week_start)
        plan, api_error = _create_plan(session, user, goals, calc, macros, week_start, replace=existing)
        return plan_view(plan, today), api_error


def _create_plan(session, user, goals, calc, macros, week_start, replace=None, seed=None):
    lookup = FoodLookup(session)
    generated = build_week_plan(calc['target'], lookup, seed or secrets.randbits(32),
                                protein_g=macros['protein'], week_start=week_start)

    if replace is not None:
        session.delete(replace)
        session.flush()   # free up the (user, week) slot before inserting

    plan = MealPlan(
        user_id=user.user_id,
        meal_plan_name=f'{goals["goal"]} - week of {week_start:%b %d}'[:50],
        meal_plan_description=(f'{goals["goal"]} plan for {goals["experience"]} level, '
                               f'about {calc["target"]} kcal a day, '
                               f'week of {week_start:%b %d, %Y}.'),
        week_start=week_start,
        goal_type=goals['goal'],
        experience=goals['experience'],
        calorie_target=calc['target'],
        maintenance_calories=calc['maintenance'],
        protein_target=macros['protein'],
        carbs_target=macros['carbs'],
        fat_target=macros['fat'],
    )
    for day_index, day in enumerate(generated['days']):
        for meal_order, meal in enumerate(day['meals']):
            meal_row = Meals(day_index=day_index, meal_number=meal_order + 1, meal_name=meal['name'])
            for item_order, food in enumerate(meal['foods']):
                meal_row.items.append(MealPlanItems(
                    item_order=item_order,
                    quantity=food['grams'],
                    serving_unit='g',
                    catalog_key=food['key'],
                    food_label=food['label'],
                    calories=food['calories'],
                    protein=food['protein'],
                    carbs=food['carbs'],
                    fat=food['fat'],
                    is_estimate=food['source'] == 'estimate',
                    food_item_id=food['food_id'],
                ))
            plan.meals.append(meal_row)

    session.add(plan)
    session.commit()
    return plan, lookup.error


def _totals(items):
    return {name: round(sum(item[name] for item in items), 1)
            for name in ('calories', 'protein', 'carbs', 'fat')}


def plan_view(plan, today=None):
    """Turn a saved MealPlan into the nested days -> meals -> foods structure
    the template loops over. Must be called while the plan's session is open."""
    today = today or date.today()
    days = [{'name': name, 'date': plan.week_start + timedelta(days=i), 'meals': []}
            for i, name in enumerate(DAY_NAMES)]

    for meal in plan.meals:   # ordered by day, then meal number
        foods = []
        for item in meal.items:   # ordered by item_order
            food_row = item.food_item
            foods.append({
                'food_item_id': item.food_item_id,
                'key': item.catalog_key,
                'label': item.food_label,
                'description': food_row.food_item_name if food_row else item.food_label,
                'fdc_id': food_row.fdc_id if food_row else None,
                'source': 'estimate' if item.is_estimate else 'usda',
                'grams': item.quantity,
                'calories': item.calories,
                'protein': item.protein,
                'carbs': item.carbs,
                'fat': item.fat,
            })
        days[meal.day_index]['meals'].append({
            'meal_id': meal.meal_id,
            'meal_number': meal.meal_number,
            'name': meal.meal_name,
            'foods': foods,
        })

    for day in days:
        for meal in day['meals']:
            meal['totals'] = _totals(meal['foods'])
        day['totals'] = _totals([food for meal in day['meals'] for food in meal['foods']])

    all_foods = [food for day in days for meal in day['meals'] for food in meal['foods']]
    return {
        'id': plan.meal_plan_id,
        'name': plan.meal_plan_name,
        'days': days,
        'today': today,
        'calories': {'target': plan.calorie_target, 'maintenance': plan.maintenance_calories},
        'macros': {'protein': plan.protein_target, 'carbs': plan.carbs_target, 'fat': plan.fat_target},
        'goal': plan.goal_type,
        'experience': plan.experience,
        'uses_estimates': any(food['source'] == 'estimate' for food in all_foods),
        'grocery_list': grocery_list(all_foods),
    }
