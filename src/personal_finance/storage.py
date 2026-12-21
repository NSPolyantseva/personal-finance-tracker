"""JSON persistence and Windows-friendly UTF-8 BOM CSV exchange."""

import csv
import json
from pathlib import Path
from typing import Iterable

from .models import BudgetLimit, Transaction

CSV_FIELDS = ["id", "tx_type", "amount", "category", "date", "description"]


def load_transactions(path: str | Path) -> list[Transaction]:
    file_path = Path(path)
    if not file_path.exists():
        return []
    raw = json.loads(file_path.read_text(encoding="utf-8"))
    return [Transaction.from_dict(item) for item in raw]


def save_transactions(path: str | Path, items: Iterable[Transaction]) -> None:
    file_path = Path(path)
    file_path.parent.mkdir(parents=True, exist_ok=True)
    payload = [item.to_dict() for item in items]
    file_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def load_budgets(path: str | Path) -> list[BudgetLimit]:
    file_path = Path(path)
    if not file_path.exists():
        return []
    raw = json.loads(file_path.read_text(encoding="utf-8"))
    return [BudgetLimit.from_dict(item) for item in raw]


def save_budgets(path: str | Path, items: Iterable[BudgetLimit]) -> None:
    file_path = Path(path)
    file_path.parent.mkdir(parents=True, exist_ok=True)
    payload = [item.to_dict() for item in items]
    file_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def export_csv(items: Iterable[Transaction], csv_path: str | Path, delimiter: str = ";") -> Path:
    """Export transactions to UTF-8 with BOM and CRLF for Russian Excel."""
    out = Path(csv_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=CSV_FIELDS, delimiter=delimiter, lineterminator="\r\n")
        writer.writeheader()
        for item in items:
            writer.writerow(item.to_dict())
    return out


def import_csv(csv_path: str | Path, delimiter: str = ";") -> list[Transaction]:
    """Import transactions from a UTF-8 or UTF-8 BOM CSV file."""
    src = Path(csv_path)
    with src.open("r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh, delimiter=delimiter)
        return [Transaction.from_dict(row) for row in reader]
