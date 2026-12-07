"""Builds a weekly meal plan from the user's profile and goal.

Steps:
  1. calorie_target()  - Mifflin-St Jeor BMR x activity factor, then
                         -400 / +400 kcal for weight loss / muscle gain
                         (same adjustment as functions/calories_calculator.py)
  2. macro_targets()   - protein by body weight, ~27% fat, carbs fill the rest
  3. build_week_plan() - splits calories across meals, picks a food for each
                         slot, and sizes the portion from USDA nutrition data

This file has no database or API code (saving plans is meal_plan_service.py).
It takes a `lookup` function that returns nutrition per 100 g for a food key, which makes it easy to test.
"""
import random
from datetime import date, timedelta

from functions.meal_plan_generator.food_catalog import (
    FOODS,
    HIGH_CALORIE_THRESHOLD,
    MEALS,
    MEALS_HIGH_CALORIE,
    foods_for_role,
)

LB_TO_KG = 0.453592
IN_TO_CM = 2.54

# Experience level doubles as a rough activity level.
ACTIVITY_FACTORS = {'Beginner': 1.375, 'Intermediate': 1.55, 'Advanced': 1.725}
GOAL_ADJUSTMENT = {'Weight Loss': -400, 'Muscle Gain': 400, 'Maintenance': 0}
PROTEIN_G_PER_KG = {'Weight Loss': 2.0, 'Muscle Gain': 1.8, 'Maintenance': 1.4}
FAT_SHARE = 0.27

# Never plan below these, whatever the goal (SDD 8.1: user safety).
CALORIE_FLOOR = {'male': 1500, 'female': 1200, 'other': 1350}

DAY_NAMES = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']


class ProfileIncomplete(Exception):
    """The user is missing age, weight, height or gender."""


def _sex(gender):
    value = (gender or '').strip().lower()
    if value.startswith('m'):
        return 'male'
    if value.startswith('f') or value.startswith('w'):
        return 'female'
    return 'other'


def calorie_target(age, gender, weight_lb, height_in, goal, experience):
    """Daily calorie target. Weight in pounds, height in inches."""
    if not all([age, weight_lb, height_in]):
        raise ProfileIncomplete('Age, weight and height are needed to build a meal plan.')

    weight_kg = float(weight_lb) * LB_TO_KG
    height_cm = float(height_in) * IN_TO_CM
    sex = _sex(gender)
    sex_constant = {'male': 5, 'female': -161, 'other': -78}[sex]

    bmr = 10 * weight_kg + 6.25 * height_cm - 5 * int(age) + sex_constant
    maintenance = bmr * ACTIVITY_FACTORS.get(experience, 1.375)
    target = max(maintenance + GOAL_ADJUSTMENT.get(goal, 0), CALORIE_FLOOR[sex])

    return {
        'bmr': round(bmr),
        'maintenance': round(maintenance),
        'target': int(round(target / 10) * 10),
        'weight_kg': weight_kg,
    }


def macro_targets(calories, weight_kg, goal):
    """Grams of protein, carbs and fat per day."""
    protein_g = weight_kg * PROTEIN_G_PER_KG.get(goal, 1.4)
    protein_g = min(protein_g, calories * 0.35 / 4)  # keep protein at or under 35% of calories
    fat_g = calories * FAT_SHARE / 9
    carbs_g = max(calories - protein_g * 4 - fat_g * 9, 0) / 4
    return {'protein': round(protein_g), 'carbs': round(carbs_g), 'fat': round(fat_g)}


def _round_portion(grams, max_g):
    step = 5 if max_g <= 50 else 10
    return max(step, min(max_g, round(grams / step) * step))


def _portion(food_key, nutrition, kcal_wanted):
    """Grams of the food that give roughly kcal_wanted, within sensible limits."""
    per_100 = nutrition['calories'] or 1
    grams = _round_portion(kcal_wanted / per_100 * 100, FOODS[food_key]['max_g'])
    factor = grams / 100
    return {
        'key': food_key,
        'label': nutrition['label'],
        'description': nutrition['description'],
        'food_id': nutrition.get('food_id'),
        'fdc_id': nutrition['fdc_id'],
        'source': nutrition['source'],
        'grams': grams,
        'calories': round(nutrition['calories'] * factor),
        'protein': round(nutrition['protein'] * factor, 1),
        'carbs': round(nutrition['carbs'] * factor, 1),
        'fat': round(nutrition['fat'] * factor, 1),
    }


def _totals(items):
    return {name: round(sum(item[name] for item in items), 1)
            for name in ('calories', 'protein', 'carbs', 'fat')}


# Order in which leftover calories are handed out when a portion hits its limit.
TOP_UP_ORDER = ['carb', 'breakfast_carb', 'fat', 'snack_fat', 'fruit', 'protein', 'breakfast_protein', 'veg']
PROTEIN_ROLES = ('protein', 'breakfast_protein')


def _slot_shares(slots, protein_share):
    """Use the protein share that fits the user's protein target, and let the
    carb slot take whatever is left so the shares still add up to 1."""
    shares = [(role, protein_share if role in PROTEIN_ROLES else share) for role, share in slots]
    carb_roles = ('carb', 'breakfast_carb')
    if not any(role in PROTEIN_ROLES for role, _ in slots) or not any(role in carb_roles for role, _ in slots):
        return slots
    others = sum(share for role, share in shares if role not in carb_roles)
    return [(role, max(1 - others, 0.15) if role in carb_roles else share) for role, share in shares]


def _build_meal(name, meal_kcal, slots, rng, lookup, avoid, protein_share):
    """Pick a food per slot and size each portion. If a portion hits its size
    limit, the leftover calories are given to the other foods in the meal."""
    chosen = []
    for role, share in _slot_shares(slots, protein_share):
        options = [key for key in foods_for_role(role) if key not in avoid] or foods_for_role(role)
        key = rng.choice(options)
        avoid.add(key)
        chosen.append({'role': role, 'key': key, 'kcal': meal_kcal * share})

    items = [_portion(c['key'], lookup(c['key']), c['kcal']) for c in chosen]

    order = sorted(range(len(chosen)), key=lambda i: TOP_UP_ORDER.index(chosen[i]['role']))
    for index in order:
        shortfall = meal_kcal - sum(item['calories'] for item in items)
        if shortfall <= 25:
            break
        chosen[index]['kcal'] += shortfall
        items[index] = _portion(chosen[index]['key'], lookup(chosen[index]['key']), chosen[index]['kcal'])

    return {'name': name, 'foods': items, 'totals': _totals(items), 'target': round(meal_kcal)}


def week_start_for(day):
    """The Monday of the week that `day` falls in."""
    return day - timedelta(days=day.weekday())


def build_week_plan(calories, lookup, seed, protein_g=None, week_start=None):
    """Seven days of meals. The same seed always gives the same plan.

    protein_g is the daily protein target. The protein foods are sized to
    cover about 85% of it (the rest comes from grains, beans, dairy, etc.).
    """
    rng = random.Random(seed)
    week_start = week_start or week_start_for(date.today())
    if protein_g:
        protein_share = min(max(protein_g * 4 * 0.85 / calories, 0.28), 0.60)
    else:
        protein_share = 0.40

    meal_layout = MEALS_HIGH_CALORIE if calories > HIGH_CALORIE_THRESHOLD else MEALS

    days = []
    for offset, day_name in enumerate(DAY_NAMES):
        avoid = set()
        meals = [_build_meal(meal_name, calories * meal_share, slots, rng, lookup, avoid, protein_share)
                 for meal_name, meal_share, slots in meal_layout]
        day_items = [item for meal in meals for item in meal['foods']]
        days.append({
            'name': day_name,
            'date': week_start + timedelta(days=offset),
            'meals': meals,
            'totals': _totals(day_items),
        })

    all_items = [item for day in days for meal in day['meals'] for item in meal['foods']]
    return {
        'days': days,
        'week_start': week_start,
        'uses_estimates': any(item['source'] == 'estimate' for item in all_items),
        'grocery_list': grocery_list(all_items),
    }


def grocery_list(items):
    """Total grams of each food for the week, largest first."""
    totals = {}
    for item in items:
        entry = totals.setdefault(item['key'], {'label': item['label'], 'grams': 0})
        entry['grams'] += item['grams']
    return sorted(totals.values(), key=lambda entry: -entry['grams'])
