"""The foods the meal planner builds meals from.

Each food has:
  label     - what the user sees
  query     - what to search for on USDA FoodData Central
  keywords  - words the USDA description must contain, so we pick
              "Chicken, broilers or fryers, breast, meat only, cooked, roasted"
              and not "Chicken nuggets"
  role      - which slot in a meal it can fill
  max_g     - largest sensible portion
  fallback  - approximate (kcal, protein, carbs, fat) per 100 g, used ONLY if
              the USDA API can't be reached. Real numbers come from USDA.

Add food by adding an entry here - nothing else needs to change.
"""

FOODS = {
    # ---- protein
    'chicken_breast': {
        'label': 'Chicken breast, roasted',
        'query': 'chicken breast meat only cooked roasted',
        'keywords': ['chicken', 'breast', 'roasted'],
        'role': 'protein',
        'max_g': 300,
        'fallback': (165, 31.0, 0.0, 3.6)
    },
    'salmon': {
        'label': 'Salmon, cooked',
        'query': 'salmon atlantic farmed cooked dry heat',
        'keywords': ['salmon', 'cooked'],
        'role': 'protein',
        'max_g': 280,
        'fallback': (206, 22.1, 0.0, 12.4)
    },

    'tuna': {
        'label': 'Tuna, canned in water',
         'query': 'tuna light canned in water drained',
         'keywords': ['tuna', 'water'],
         'role': 'protein',
         'max_g': 250,
         'fallback': (116, 25.5, 0.0, 0.8)
    },

    'lean_beef': {
        'label': 'Lean ground beef (90%), cooked',
        'query': 'beef ground 90% lean meat cooked pan-browned',
        'keywords': ['beef', 'ground', '90%', 'cooked'],
        'role': 'protein',
        'max_g': 250,
        'fallback': (217, 26.1, 0.0, 11.7)
    },
    'turkey_breast': {
        'label': 'Turkey breast, roasted',
        'query': 'turkey breast meat only roasted',
        'keywords': ['turkey', 'breast', 'roasted'],
        'role': 'protein',
        'max_g': 300,
        'fallback': (147, 30.1, 0.0, 2.1)
    },
    'tofu': {
        'label': 'Tofu, firm',
        'query': 'tofu firm prepared with calcium sulfate',
        'keywords': ['tofu', 'firm'],
        'role': 'protein',
        'max_g': 300,
        'fallback': (144, 17.3, 2.8, 8.7)
    },
    'lentils': {
        'label': 'Lentils, boiled',
        'query': 'lentils mature seeds cooked boiled without salt',
        'keywords': ['lentils', 'boiled'],
        'role': 'protein',
        'max_g': 300,
        'fallback': (116, 9.0, 20.1, 0.4)
    },

    # ---- breakfast protein
    'eggs': {
        'label': 'Eggs, hard-boiled',
        'query': 'egg whole cooked hard-boiled',
        'keywords': ['egg', 'hard-boiled'],
        'role': 'breakfast_protein',
        'max_g': 200,
        'fallback' :(155, 12.6, 1.1, 10.6)
    },
    'greek_yogurt': {
        'label': 'Greek yogurt, plain nonfat',
        'query': 'yogurt greek plain nonfat',
        'keywords': ['yogurt', 'greek', 'nonfat'],
        'role': 'breakfast_protein',
        'max_g': 350,
        'fallback': (59, 10.2, 3.6, 0.4)
    },
    'cottage_cheese': {
        'label': 'Cottage cheese, low-fat',
        'query': 'cheese cottage low-fat 2% milkfat',
        'keywords': ['cottage', 'low-fat'],
        'role': 'breakfast_protein',
        'max_g': 300,
        'fallback': (81, 10.5, 4.8, 2.3)
    },

    # ---- carbs
    'brown_rice': {
        'label': 'Brown rice, cooked',
        'query': 'rice brown long-grain cooked',
        'keywords': ['rice', 'brown', 'cooked'],
        'role': 'carb',
        'max_g': 450,
        'fallback': (112, 2.3, 23.5, 0.8)
    },
    'quinoa': {
        'label': 'Quinoa, cooked',
        'query': 'quinoa cooked',
        'keywords': ['quinoa', 'cooked'],
        'role': 'carb',
        'max_g': 450,
        'fallback': (120, 4.4, 21.3, 1.9)
    },
    'sweet_potato': {
        'label': 'Sweet potato, baked',
        'query': 'sweet potato cooked baked in skin without salt',
        'keywords': ['sweet potato', 'baked'],
        'role': 'carb',
        'max_g': 500,
        'fallback': (90, 2.0, 20.7, 0.2)
    },
    'potato': {
        'label': 'Potato, baked',
        'query': 'potatoes baked flesh and skin without salt',
        'keywords': ['potato', 'baked'],
        'role': 'carb',
        'max_g': 500,
        'fallback' :(93, 2.5, 21.2, 0.1)
    },
    'black_beans': {
        'label': 'Black beans, boiled',
        'query': 'beans black mature seeds cooked boiled without salt',
        'keywords': ['beans', 'black', 'boiled'],
        'role': 'carb',
        'max_g': 400,
        'fallback': (132, 8.9, 23.7, 0.5)
    },

    # ---- breakfast carbs
    'oats': {
        'label': 'Rolled oats (dry)',
        'query': 'oats regular and quick not fortified dry',
        'keywords': ['oats', 'dry'],
        'role': 'breakfast_carb',
        'max_g': 120,
        'fallback': (379, 13.2, 67.7, 6.5)
    },
    'wheat_bread': {
        'label': 'Whole-wheat bread',
        'query': 'bread whole-wheat commercially prepared',
        'keywords': ['bread', 'whole-wheat'],
        'role': 'breakfast_carb',
        'max_g': 150,
        'fallback': (252, 12.4, 42.7, 3.5)
    },

    # ---- vegetables
    'broccoli': {
        'label': 'Broccoli, boiled',
        'query': 'broccoli cooked boiled drained without salt',
        'keywords': ['broccoli', 'boiled'],
        'role': 'veg',
        'max_g': 250,
        'fallback': (35, 2.4, 7.2, 0.4)
    },
    'spinach': {
        'label': 'Spinach, raw',
        'query': 'spinach raw',
        'keywords': ['spinach', 'raw'],
        'role': 'veg',
        'max_g': 150,
        'fallback':(23, 2.9, 3.6, 0.4)
    },
    'green_beans': {
        'label':'Green beans, boiled',
        'query': 'beans snap green cooked boiled drained without salt',
        'keywords': ['green', 'boiled'],
        'role': 'veg',
        'max_g': 250,
        'fallback': (35, 1.9, 7.9, 0.3)
    },
    'carrots': {
        'label': 'Carrots, raw',
        'query': 'carrots raw',
        'keywords': ['carrots', 'raw'],
        'role': 'veg',
        'max_g': 200,
        'fallback': (41, 0.9, 9.6, 0.2)
    },

    # ---- fruit
    'banana': {
        'label': 'Banana',
        'query': 'bananas raw',
        'keywords': ['bananas', 'raw'],
        'role': 'fruit',
        'max_g': 200,
        'fallback': (89, 1.1, 22.8, 0.3)
    },
    'apple': {
        'label': 'Apple',
        'query': 'apples raw with skin',
        'keywords': ['apples', 'raw'],
        'role': 'fruit',
        'max_g': 250,
        'fallback': (52, 0.3, 13.8, 0.2)
    },
    'blueberries': {
        'label': 'Blueberries',
        'query': 'blueberries raw',
        'keywords': ['blueberries', 'raw'],
        'role': 'fruit',
        'max_g': 200,
        'fallback': (57, 0.7, 14.5, 0.3)
    },

    # ---- fats
    'olive_oil': {
        'label': 'Olive oil',
        'query': 'oil olive salad or cooking',
        'keywords': ['oil', 'olive'],
        'role': 'fat',
        'max_g': 20,
        'fallback': (884, 0.0, 0.0, 100.0)
    },
    'avocado': {
        'label': 'Avocado',
        'query': 'avocados raw all commercial varieties',
        'keywords': ['avocados', 'raw'],
        'role': 'fat',
        'max_g': 150,
        'fallback': (160, 2.0, 8.5, 14.7)
    },
    'almonds': {
        'label': 'Almonds',
        'query': 'nuts almonds',
        'keywords': ['almonds'],
        'role': 'snack_fat',
        'max_g': 50,
        'fallback': (579, 21.2, 21.6, 49.9)
    },
    'peanut_butter': {
        'label': 'Peanut butter, smooth',
        'query': 'peanut butter smooth style without salt',
        'keywords': ['peanut butter', 'smooth'],
        'role': 'snack_fat',
        'max_g': 40,
        'fallback': (588, 25.1, 20.0, 50.4)
    },
}

# Each meal: share of the day's calories, and the slots it's made of with
# each slot's share of that meal's calories.
MEALS = [
    ('Breakfast', 0.25, [('breakfast_protein', 0.40), ('breakfast_carb', 0.45), ('fruit', 0.15)]),
    ('Lunch', 0.30, [('protein', 0.40), ('carb', 0.35), ('veg', 0.10), ('fat', 0.15)]),
    ('Dinner', 0.35, [('protein', 0.40), ('carb', 0.35), ('veg', 0.10), ('fat', 0.15)]),
    ('Snack', 0.10, [('fruit', 0.45), ('snack_fat', 0.55)]),
]


# Bigger plans (over 2,800 kcal) add a second snack instead of making every
# portion huge.
MEALS_HIGH_CALORIE = [
    ('Breakfast', 0.22, MEALS[0][2]),
    ('Lunch', 0.27, MEALS[1][2]),
    ('Dinner', 0.31, MEALS[2][2]),
    ('Snack', 0.10, MEALS[3][2]),
    ('Evening snack', 0.10, [('breakfast_protein', 0.50), ('fruit', 0.20), ('snack_fat', 0.30)]),
]
HIGH_CALORIE_THRESHOLD = 2800


def foods_for_role(role):
    return [key for key, food in FOODS.items() if food['role'] == role]
