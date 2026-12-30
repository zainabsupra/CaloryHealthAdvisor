import unittest


def compute_daily_totals(items):
    return {
        "calories": sum(item["calories"] for item in items),
        "protein": sum(item["protein"] for item in items),
        "carbs": sum(item["carbs"] for item in items),
        "fat": sum(item["fat"] for item in items),
    }


def normalize_goal_target(requested_calories: int, min_safe_calories: int = 1200) -> int:
    return max(requested_calories, min_safe_calories)


def require_bearer_user(auth_header: str | None) -> str:
    if not auth_header or not auth_header.startswith("Bearer "):
        raise PermissionError("401 Unauthorized")
    token = auth_header.removeprefix("Bearer ").strip()
    if not token:
        raise PermissionError("401 Unauthorized")
    return "user-1"


def assert_owner(record_owner_id: str, session_user_id: str) -> None:
    if record_owner_id != session_user_id:
        raise PermissionError("403 Forbidden")


class TestMilestone1Week6To9(unittest.TestCase):
    def test_daily_totals_calculation_and_edits_deletes(self):
        meals_by_id = {
            "m1": {"id": "m1", "user_id": "u1", "calories": 400, "protein": 30, "carbs": 40, "fat": 12},
            "m2": {"id": "m2", "user_id": "u1", "calories": 600, "protein": 45, "carbs": 55, "fat": 20},
        }

        totals = compute_daily_totals(list(meals_by_id.values()))
        self.assertEqual(totals["calories"], 1000)

        meals_by_id["m2"]["calories"] = 500
        totals_after_edit = compute_daily_totals(list(meals_by_id.values()))
        self.assertEqual(totals_after_edit["calories"], 900)

        del meals_by_id["m1"]
        totals_after_delete = compute_daily_totals(list(meals_by_id.values()))
        self.assertEqual(totals_after_delete["calories"], 500)

    def test_goal_calorie_target_enforces_safe_minimum(self):
        self.assertEqual(normalize_goal_target(500), 1200)
        self.assertEqual(normalize_goal_target(1850), 1850)

    def test_protected_routes_reject_missing_token(self):
        for bad_header in (None, "", "Basic abc", "Bearer ", "Bearer    "):
            with self.subTest(header=bad_header):
                with self.assertRaises(PermissionError):
                    require_bearer_user(bad_header)

        self.assertEqual(require_bearer_user("Bearer valid-token"), "user-1")

    def test_cross_user_access_rejected_for_meals_and_workouts(self):
        meal_user_b = {"id": "meal-9", "user_id": "user-b"}
        workout_user_b = {"id": "wk-4", "user_id": "user-b"}

        with self.assertRaises(PermissionError):
            assert_owner(meal_user_b["user_id"], "user-a")

        with self.assertRaises(PermissionError):
            assert_owner(workout_user_b["user_id"], "user-a")

        assert_owner(meal_user_b["user_id"], "user-b")


if __name__ == "__main__":
    unittest.main()