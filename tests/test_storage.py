import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from personal_finance.models import BudgetLimit, Transaction
from personal_finance.storage import export_csv, import_csv, load_budgets, load_transactions, save_budgets, save_transactions


class TestStorage(unittest.TestCase):
    def test_json_and_csv_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            tx_path = Path(tmp) / "tx.json"
            csv_path = Path(tmp) / "tx.csv"
            txs = [Transaction(1, "expense", Decimal("1250.50"), "Продукты", "2026-12-10", "Магазин")]
            save_transactions(tx_path, txs)
            loaded = load_transactions(tx_path)
            self.assertEqual(len(loaded), 1)
            self.assertEqual(loaded[0].amount, Decimal("1250.50"))

            export_csv(loaded, csv_path)
            raw_bytes = csv_path.read_bytes()
            self.assertTrue(raw_bytes.startswith(b"\xef\xbb\xbf"))
            reimported = import_csv(csv_path)
            self.assertEqual(reimported[0].category, "Продукты")

    def test_budgets_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            b_path = Path(tmp) / "budgets.json"
            save_budgets(b_path, [BudgetLimit("2026-12", "Транспорт", Decimal("5000.00"))])
            loaded = load_budgets(b_path)
            self.assertEqual(loaded[0].limit_amount, Decimal("5000.00"))


if __name__ == "__main__":
    unittest.main()
