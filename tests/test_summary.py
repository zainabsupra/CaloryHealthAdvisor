import unittest
from services.summary import net_calories, remaining_budget

class TestSummary(unittest.TestCase):
    def test_net_and_remaining(self):
        net = net_calories(1800, 350)
        self.assertEqual(net, 1450)
        self.assertEqual(remaining_budget(2000, net), 550)

if __name__ == "__main__":
    unittest.main()
