"""Command-line interface for the personal finance tracker."""

import argparse
from pathlib import Path

from .analytics import format_report
from .budget import check_budget_status, set_monthly_budget
from .services import add_transaction, delete_transaction, list_transactions
from .storage import export_csv, import_csv, load_budgets, load_transactions, save_budgets, save_transactions

DEFAULT_TX_PATH = Path("data/sample_transactions.json")
DEFAULT_BUDGET_PATH = Path("data/sample_budgets.json")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Учет и анализ личных финансов")
    parser.add_argument("--tx-file", default=str(DEFAULT_TX_PATH), help="Путь к JSON транзакций")
    parser.add_argument("--budget-file", default=str(DEFAULT_BUDGET_PATH), help="Путь к JSON бюджетов")
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="Добавить операцию")
    p_add.add_argument("--type", required=True, choices=["income", "expense"])
    p_add.add_argument("--amount", required=True)
    p_add.add_argument("--category", required=True)
    p_add.add_argument("--date", required=True)
    p_add.add_argument("--desc", default="")

    p_list = sub.add_parser("list", help="Список операций")
    p_list.add_argument("--month", default=None)
    p_list.add_argument("--category", default=None)
    p_list.add_argument("--type", default=None)

    p_del = sub.add_parser("delete", help="Удалить операцию по ID")
    p_del.add_argument("--id", type=int, required=True)

    p_bset = sub.add_parser("budget-set", help="Задать месячный лимит")
    p_bset.add_argument("--month", required=True)
    p_bset.add_argument("--category", required=True)
    p_bset.add_argument("--limit", required=True)

    p_bstat = sub.add_parser("budget-status", help="Проверить статус бюджета")
    p_bstat.add_argument("--month", required=True)

    p_rep = sub.add_parser("report", help="Сформировать финансовый отчет")
    p_rep.add_argument("--month", default=None)

    p_exp = sub.add_parser("export-csv", help="Экспорт в CSV")
    p_exp.add_argument("--out", required=True)

    p_imp = sub.add_parser("import-csv", help="Импорт из CSV")
    p_imp.add_argument("--src", required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    txs = load_transactions(args.tx_file)
    budgets = load_budgets(args.budget_file)

    if args.command == "add":
        created = add_transaction(txs, args.type, args.amount, args.category, args.date, args.desc)
        save_transactions(args.tx_file, txs)
        print(f"Добавлена операция #{created.id}: {created.category} {created.amount:.2f} руб.")
    elif args.command == "list":
        for tx in list_transactions(txs, month=args.month, category=args.category, tx_type=args.type):
            print(f"[{tx.id}] {tx.date} | {tx.tx_type:7} | {tx.category} | {tx.amount:.2f} | {tx.description}")
    elif args.command == "delete":
        removed = delete_transaction(txs, args.id)
        if removed:
            save_transactions(args.tx_file, txs)
            print(f"Операция #{args.id} удалена.")
        else:
            print(f"Операция #{args.id} не найдена.")
    elif args.command == "budget-set":
        lim = set_monthly_budget(budgets, args.month, args.category, args.limit)
        save_budgets(args.budget_file, budgets)
        print(f"Лимит установлен: {lim.month} / {lim.category} = {lim.limit_amount:.2f} руб.")
    elif args.command == "budget-status":
        for row in check_budget_status(args.month, txs, budgets):
            print(
                f"{row['category']}: {row['spent']:.2f} / {row['limit']:.2f} руб. "
                f"({row['usage_pct']}%, статус: {row['status']})"
            )
    elif args.command == "report":
        print(format_report(txs, month=args.month))
    elif args.command == "export-csv":
        out = export_csv(txs, args.out)
        print(f"Экспорт завершен: {out}")
    elif args.command == "import-csv":
        imported = import_csv(args.src)
        save_transactions(args.tx_file, imported)
        print(f"Импортировано операций: {len(imported)}")
    return 0
