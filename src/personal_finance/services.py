"""CRUD services and filtering for personal finance transactions."""

from decimal import Decimal
from typing import Optional

from .models import Transaction, validate_amount, validate_date, validate_tx_type


def next_transaction_id(transactions: list[Transaction]) -> int:
    return max((t.id for t in transactions), default=0) + 1


def add_transaction(
    transactions: list[Transaction],
    tx_type: str,
    amount: str | int | float | Decimal,
    category: str,
    date: str,
    description: str = "",
) -> Transaction:
    tx = Transaction(
        id=next_transaction_id(transactions),
        tx_type=tx_type,
        amount=validate_amount(amount),
        category=category,
        date=date,
        description=description,
    )
    transactions.append(tx)
    return tx


def edit_transaction(transactions: list[Transaction], tx_id: int, **fields) -> Transaction:
    for tx in transactions:
        if tx.id == tx_id:
            if "tx_type" in fields and fields["tx_type"] is not None:
                tx.tx_type = validate_tx_type(fields["tx_type"])
            if "amount" in fields and fields["amount"] is not None:
                tx.amount = validate_amount(fields["amount"])
            if "category" in fields and fields["category"] is not None:
                cat = str(fields["category"]).strip()
                if not cat:
                    raise ValueError("Категория не может быть пустой")
                tx.category = cat
            if "date" in fields and fields["date"] is not None:
                tx.date = validate_date(fields["date"])
            if "description" in fields and fields["description"] is not None:
                tx.description = str(fields["description"]).strip()
            return tx
    raise KeyError(f"Транзакция с id={tx_id} не найдена")


def delete_transaction(transactions: list[Transaction], tx_id: int) -> bool:
    for idx, tx in enumerate(transactions):
        if tx.id == tx_id:
            transactions.pop(idx)
            return True
    return False


def list_transactions(
    transactions: list[Transaction],
    month: Optional[str] = None,
    category: Optional[str] = None,
    tx_type: Optional[str] = None,
) -> list[Transaction]:
    result = list(transactions)
    if month:
        result = [t for t in result if t.date.startswith(month)]
    if category:
        cat_l = category.strip().lower()
        result = [t for t in result if t.category.lower() == cat_l]
    if tx_type:
        tx_t = validate_tx_type(tx_type)
        result = [t for t in result if t.tx_type == tx_t]
    return sorted(result, key=lambda t: (t.date, t.id))


def list_categories(transactions: list[Transaction]) -> list[str]:
    return sorted({t.category for t in transactions})
