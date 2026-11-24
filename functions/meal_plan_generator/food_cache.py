"""Gets nutrition for catalog foods, using the food_items table as a cache.

The first time a food is needed it's looked up on USDA FoodData Central and
saved to food_items. After that it's read from the database, so the API is
only called once per food - important with DEMO_KEY's 30 requests/hour.
"""
from flask import current_app
from sqlalchemy import select

from database.database import SessionLocal
from database.models import FoodItems
from functions.meal_plan_generator.food_catalog import FOODS
from functions.usda_api import UsdaApiError, search_foods


def _best_match(results, keywords):
    """First result whose description contains every keyword, else the first
    result that at least has calorie data."""
    usable = [food for food in results if food['calories'] is not None]
    for food in usable:
        description = food['description'].lower()
        if all(word.lower() in description for word in keywords):
            return food
    return usable[0] if usable else None


def _from_row(key, row):
    return {
        'key': key, 'label': FOODS[key]['label'], 'description': row.food_item_name,
        'food_id': row.food_item_id, 'fdc_id': row.fdc_id, 'source': 'usda',
        'calories': row.calories_per_100g, 'protein': row.protein_per_100g or 0,
        'carbs': row.carbs_per_100g or 0, 'fat': row.fats_per_100g or 0,
    }


def _fallback(key):
    kcal, protein, carbs, fat = FOODS[key]['fallback']
    return {
        'key': key, 'label': FOODS[key]['label'], 'description': FOODS[key]['label'],
        'food_id': None, 'fdc_id': None, 'source': 'estimate',
        'calories': kcal, 'protein': protein, 'carbs': carbs, 'fat': fat,
    }


class FoodLookup:
    """Callable used by the meal planner: lookup('chicken_breast') -> nutrition.

    It works inside the database session it is given. Each new food is
    committed as soon as it is fetched, so it stays cached even if the rest
    of the plan fails.

    If the API fails once, it isn't called again for the rest of this
    lookup's life (one page load), so a bad connection doesn't make the
    page wait on 20 timeouts.
    """

    def __init__(self, session, use_api=True):
        self.session = session
        self.use_api = use_api
        self.error = None
        self._memo = {}

    def __call__(self, key):
        if key not in self._memo:
            self._memo[key] = self._load(key)
        return self._memo[key]

    def _load(self, key):
        row = self.session.scalar(select(FoodItems).where(FoodItems.catalog_key == key))
        if row is not None and row.calories_per_100g is not None:
            return _from_row(key, row)
        if not self.use_api:
            return _fallback(key)

        food = FOODS[key]
        try:
            match = _best_match(search_foods(food['query'], page_size=10), food['keywords'])
        except UsdaApiError as exc:
            current_app.logger.warning('USDA lookup failed for %s: %s', key, exc)
            self.error = str(exc)
            self.use_api = False
            return _fallback(key)

        if match is None:
            current_app.logger.warning('No USDA match for %s', key)
            return _fallback(key)

        row = row or FoodItems(catalog_key=key)
        row.fdc_id = match['fdc_id']
        row.food_item_name = match['description'][:200]
        row.data_type = (match['data_type'] or '')[:30] or None
        row.calories_per_100g = match['calories']
        row.protein_per_100g = match['protein']
        row.carbs_per_100g = match['carbs']
        row.fats_per_100g = match['fat']
        self.session.add(row)
        self.session.commit()
        return _from_row(key, row)


def prefetch_all():
    """Look up every catalog food now. Returns (fetched, failed, error)."""
    with SessionLocal() as session:
        lookup = FoodLookup(session)
        results = [lookup(key) for key in FOODS]
    fetched = sum(1 for food in results if food['source'] == 'usda')
    return fetched, len(results) - fetched, lookup.error
