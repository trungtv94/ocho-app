#!/usr/bin/env python3
"""OchoApp — Entry point."""

import sys
from pathlib import Path

from PyQt6.QtWidgets import QApplication

from app.main_window import MainWindow


def load_stylesheet() -> str:
    """Load QSS theme file."""
    qss_path = Path(__file__).parent / "app" / "styles" / "theme.qss"
    if qss_path.exists():
        return qss_path.read_text(encoding="utf-8")
    return ""


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")  # Cross-platform consistent look
    app.setStyleSheet(load_stylesheet())

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
