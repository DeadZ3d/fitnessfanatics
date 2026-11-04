"""Client for the USDA FoodData Central (FDC) API.

Docs: https://fdc.nal.usda.gov/api-guide

Get a free API key at https://fdc.nal.usda.gov/api-key-signup and put it in
your .env file as USDA_API_KEY. Without one, the shared DEMO_KEY is used,
which only allows 30 requests per hour / 50 per day.

Never put the key in front-end code or commit it to GitHub - USDA disables
keys it finds in public repositories (see SDD section 8.3).
"""
import requests
from flask import current_app

BASE_URL = 'https://api.nal.usda.gov/fdc/v1'
TIMEOUT_SECONDS = 8

# Foundation and SR Legacy are USDA's lab-analyzed generic foods ("Chicken
# breast, roasted"). Branded is packaged products from manufacturers.
GENERIC_DATA_TYPES = ['Foundation', 'SR Legacy']

# FDC nutrient IDs. Search results use 'nutrientId'; older responses only
# have the 3-digit 'nutrientNumber', so both are mapped.
NUTRIENT_IDS = {
    'calories': [1008, 2047, 2048],   # Energy; Foundation foods often only have the Atwater versions
    'protein': [1003],
    'fat': [1004],
    'carbs': [1005],
    'fiber': [1079],
    'sugar': [2000],
    'sodium': [1093],
}
NUMBER_TO_ID = {'208': 1008, '957': 2047, '958': 2048, '203': 1003, '204': 1004,
                '205': 1005, '291': 1079, '269': 2000, '307': 1093}


class UsdaApiError(Exception):
    """Raised when FoodData Central can't be reached or rejects the request."""


def _api_key():
    return current_app.config.get('USDA_API_KEY') or 'DEMO_KEY'


def _request(method, path, **kwargs):
    url = f'{BASE_URL}{path}'
    params = kwargs.pop('params', {})
    params['api_key'] = _api_key()
    try:
        response = requests.request(method, url, params=params, timeout=TIMEOUT_SECONDS, **kwargs)
    except requests.RequestException as exc:
        raise UsdaApiError('Could not reach USDA FoodData Central.') from exc

    if response.status_code == 429:
        raise UsdaApiError('USDA API rate limit reached. Try again in an hour, '
                           'or set your own USDA_API_KEY.')
    if response.status_code == 403:
        raise UsdaApiError('USDA API key was rejected. Check USDA_API_KEY in your .env file.')
    if response.status_code == 404:
        return None
    if not response.ok:
        raise UsdaApiError(f'USDA API returned an error ({response.status_code}).')
    return response.json()


def search_foods(query, page_size=10, data_types=None):
    """Search FDC and return a list of parsed foods (nutrients per 100 g)."""
    body = {
        'query': query,
        'pageSize': page_size,
        'dataType': data_types or GENERIC_DATA_TYPES,
    }
    data = _request('POST', '/foods/search', json=body) or {}
    return [parse_food(food) for food in data.get('foods', [])]


def get_food(fdc_id):
    """Look up one food by its FDC ID. Returns None if it doesn't exist."""
    data = _request('GET', f'/food/{int(fdc_id)}', params={'format': 'abridged'})
    return parse_food(data) if data else None


def _nutrient_values(raw_nutrients):
    """Turn FDC's nutrient list into {nutrient_id: (value, unit)}.

    Handles the three shapes FDC uses:
      search:   {'nutrientId': 1003, 'value': 24.9, 'unitName': 'G'}
      abridged: {'number': '203', 'amount': 24.9, 'unitName': 'G'}
      full:     {'nutrient': {'id': 1003, 'unitName': 'g'}, 'amount': 24.9}
    """
    values = {}
    for item in raw_nutrients or []:
        nested = item.get('nutrient') or {}
        nutrient_id = item.get('nutrientId') or nested.get('id')
        if nutrient_id is None:
            number = str(item.get('nutrientNumber') or item.get('number') or nested.get('number') or '')
            nutrient_id = NUMBER_TO_ID.get(number)
        value = item.get('value', item.get('amount'))
        unit = (item.get('unitName') or nested.get('unitName') or '').upper()
        if nutrient_id is not None and value is not None:
            values.setdefault(int(nutrient_id), (float(value), unit))
    return values


def parse_food(raw):
    """Flatten an FDC food into the fields the app uses.

    For Foundation, SR Legacy and Branded search results, FDC reports
    nutrient amounts per 100 g of the food.
    """
    values = _nutrient_values(raw.get('foodNutrients'))

    def pick(name):
        for nutrient_id in NUTRIENT_IDS[name]:
            if nutrient_id in values:
                amount, unit = values[nutrient_id]
                if name == 'calories' and unit not in ('KCAL', ''):
                    continue  # skip kJ entries
                return round(amount, 2)
        return None

    food = {
        'fdc_id': raw.get('fdcId'),
        'description': raw.get('description', 'Unknown food'),
        'data_type': raw.get('dataType'),
        'brand': raw.get('brandOwner') or raw.get('brandName'),
        'serving_size': raw.get('servingSize'),
        'serving_unit': raw.get('servingSizeUnit'),
    }
    for name in NUTRIENT_IDS:
        food[name] = pick(name)

    # A few foods have macros but no energy row. Estimate it with 4/4/9.
    if food['calories'] is None and None not in (food['protein'], food['carbs'], food['fat']):
        food['calories'] = round(4 * food['protein'] + 4 * food['carbs'] + 9 * food['fat'], 1)
    return food


def fdc_url(fdc_id):
    """Link to the food's page on the FoodData Central website."""
    return f'https://fdc.nal.usda.gov/food-details/{fdc_id}/nutrients'
