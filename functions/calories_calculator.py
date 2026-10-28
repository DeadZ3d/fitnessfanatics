


# calculating the average calorie intake in a 5day duration
def calories_calculator():

    first_day = 1670
    second_day = 1800
    third_day = 2500
    fourth_day = 1800
    fifth_day = 2250

    calories_intake = (first_day + second_day + third_day + fourth_day + fifth_day) / 5

    return int(calories_intake)

# calculate the calories to take based on the user's goal
def calories_to_take_calculator():

    goal = input('Please enter your goal: ')
    starting_weight = 180.0
    current_weight = 180.0
    calories_eaten_surplus = 0
    eaten_surplus_average = 0
    calories_eaten_cut = 0
    eaten_cut_average = 0
    maintenance_calories = 0

    if starting_weight == current_weight:
        maintenance_calories = calories_calculator()
    elif starting_weight > current_weight:
        calories_eaten_surplus = (current_weight - starting_weight) * 5.6  # (4 + 4 + 9) / 3
        eaten_surplus_average = calories_eaten_surplus / 5
        maintenance_calories = calories_calculator() - calories_eaten_surplus
    else:
        calories_eaten_cut = (starting_weight - current_weight) * 5.6  # (4 + 4 + 9) / 3
        eaten_cut_average = calories_eaten_cut / 5
        maintenance_calories = calories_calculator() + eaten_cut_average

    if goal == 'Weight Loss':
        return int(maintenance_calories) - 400
    elif goal == 'Muscle Gain':
        return int(maintenance_calories) + 400
    else:
        return int(maintenance_calories)


def main():

    calories_taken = calories_calculator()

    print(f'The average calories you have taken is: {calories_taken}cal')

    calories_take = calories_to_take_calculator()

    print(f'Your calories intake based on your goal is: {calories_take}cal')




if __name__ == '__main__':
    main()