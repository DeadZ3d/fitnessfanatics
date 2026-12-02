def get_submitted_foods(form, food_count, allowed_foods, id_field):

    submitted_foods = []
    submitted_ids = set()

    for index in range(food_count):

        try:
            food_id = int(form.get(f'{id_field}_{index}') or '')
            quantity = float(form.get(f'quantity_{index}') or '')

        except (ValueError, TypeError):
            raise ValueError('Invalid food submission.')

        if food_id not in allowed_foods:
            raise ValueError('Invalid food submitted.')

        if food_id in submitted_ids:
            raise ValueError('Duplicate food submitted.')

        if quantity <= 0:
            raise ValueError('Please enter a valid quantity.')

        submitted_ids.add(food_id)

        submitted_foods.append({
            'food_id': food_id,
            'quantity': quantity
        })

    return submitted_foods