def clamp_calorie_target(target_calories: int, sex: str = "female") -> int:
    floor = 1500 if sex.lower() == "male" else 1200
    return max(int(target_calories), floor)

def sum_daily_calories(meal_calories: list[int | float]) -> int:
    return int(round(sum(meal_calories)))
