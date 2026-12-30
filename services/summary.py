def net_calories(food_calories: int, workout_calories: int) -> int:
    return int(food_calories) - max(int(workout_calories), 0)

def remaining_budget(calorie_target: int, net_food_calories: int) -> int:
    return int(calorie_target) - int(net_food_calories)
