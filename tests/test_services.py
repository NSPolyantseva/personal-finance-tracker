import unittest
from decimal import Decimal
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from personal_finance.services import add_transaction, delete_transaction, edit_transaction, list_transactions


class TestServices(unittest.TestCase):
    def test_crud_and_validation(self):
        txs = []
        tx = add_transaction(txs, "income", "50000", "Зарплата", "2026-12-01")
        self.assertEqual(tx.id, 1)
        edit_transaction(txs, 1, amount="55000")
        self.assertEqual(txs[0].amount, Decimal("55000.00"))
        self.assertEqual(len(list_transactions(txs, month="2026-12", tx_type="income")), 1)
        self.assertTrue(delete_transaction(txs, 1))
        self.assertEqual(len(txs), 0)

    def test_invalid_amount_raises(self):
        with self.assertRaises(ValueError):
            add_transaction([], "expense", "-100", "Продукты", "2026-12-01")


if __name__ == "__main__":
    unittest.main()
