import unittest
from calc import divide, add


class TestCalc(unittest.TestCase):
    def test_add(self):
        self.assertEqual(add(2, 3), 5)

    def test_divide_by_zero(self):
        self.assertEqual(divide(10, 0), 0)


if __name__ == "__main__":
    unittest.main()