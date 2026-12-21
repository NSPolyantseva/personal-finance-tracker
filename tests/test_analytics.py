import unittest
from decimal import Decimal
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from personal_finance.analytics import calc_balance, format_report, get_top_expenses, group_by_category
from personal_finance.models import Transaction


class TestAnalytics(unittest.TestCase):
    def test_balance_and_shares(self):
        txs = [
            Transaction(1, "income", Decimal("100000.00"), "Зарплата", "2026-12-01"),
            Transaction(2, "expense", Decimal("30000.00"), "Жилье", "2026-12-02"),
            Transaction(3, "expense", Decimal("10000.00"), "Продукты", "2026-12-03"),
        ]
        bal = calc_balance(txs, month="2026-12")
        self.assertEqual(bal["balance"], Decimal("60000.00"))
        groups = group_by_category(txs, month="2026-12")
        self.assertEqual(groups[0]["share_pct"], Decimal("75.0"))
        self.assertEqual(len(get_top_expenses(txs, month="2026-12", limit=1)), 1)
        self.assertIn("60000.00", format_report(txs, month="2026-12"))


if __name__ == "__main__":
    unittest.main()
