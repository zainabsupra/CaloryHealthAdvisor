from services.nutrition import clamp_calorie_target, sum_daily_calories

def test_clamp_calorie_target():
    assert clamp_calorie_target(900, "female") == 1200
    assert clamp_calorie_target(1100, "male") == 1500
    assert clamp_calorie_target(2100, "female") == 2100

def test_sum_daily_calories():
    assert sum_daily_calories([450, 620.4, 300]) == 1370
