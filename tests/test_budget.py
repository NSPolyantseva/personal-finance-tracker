import unittest
from decimal import Decimal
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from personal_finance.budget import check_budget_status, get_budget_alerts, set_monthly_budget
from personal_finance.models import Transaction


class TestBudget(unittest.TestCase):
    def test_budget_thresholds(self):
        budgets = []
        set_monthly_budget(budgets, "2026-12", "Продукты", "10000")
        set_monthly_budget(budgets, "2026-12", "Транспорт", "5000")
        set_monthly_budget(budgets, "2026-12", "Связь", "2000")
        txs = [
            Transaction(1, "expense", Decimal("8500.00"), "Продукты", "2026-12-05"),
            Transaction(2, "expense", Decimal("5500.00"), "Транспорт", "2026-12-06"),
            Transaction(3, "expense", Decimal("900.00"), "Связь", "2026-12-07"),
        ]
        statuses = {row["category"]: row["status"] for row in check_budget_status("2026-12", txs, budgets)}
        self.assertEqual(statuses["Продукты"], "warning")
        self.assertEqual(statuses["Транспорт"], "exceeded")
        self.assertEqual(statuses["Связь"], "ok")
        self.assertEqual(len(get_budget_alerts("2026-12", txs, budgets)), 2)


if __name__ == "__main__":
    unittest.main()
