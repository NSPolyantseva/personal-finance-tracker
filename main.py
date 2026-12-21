"""Entry point for the personal finance CLI application."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from personal_finance.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
