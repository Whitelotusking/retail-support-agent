"""验证第 00 课可复现的订单练习。使用 Python 标准库运行。"""

import subprocess
import sys
import unittest
from pathlib import Path


LAB = Path(__file__).resolve().parents[1] / "docs/course/lab00/inspect_order.py"


def query(customer: str, order: str, *flags: str) -> str:
    result = subprocess.run(
        [sys.executable, str(LAB), "--customer", customer, "--order", order, *flags],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return result.stdout.strip()


class Lesson00Test(unittest.TestCase):
    def test_customers_see_their_own_order(self) -> None:
        self.assertEqual(query("A", "O1001"), "O1001 | 配送中")
        self.assertEqual(query("B", "O1002"), "O1002 | 已送达")

    def test_foreign_and_missing_orders_return_the_same_message(self) -> None:
        for order in ("O1001", "O9999"):
            with self.subTest(order=order):
                self.assertEqual(query("B", order), "当前顾客查不到这笔订单")

    def test_delivery_update_lasts_for_one_exercise(self) -> None:
        self.assertEqual(query("A", "O1001", "--delivered"), "O1001 | 已送达")
        self.assertEqual(query("A", "O1001"), "O1001 | 配送中")


if __name__ == "__main__":
    unittest.main()
