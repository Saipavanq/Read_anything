"""PySide6 application bootstrap for Read Aloud.

Minimal scaffold: tray, hotkeys, services and the full window arrive in later
tasks. Set ``QT_QPA_PLATFORM=offscreen`` to run without a display (CI/tests).
"""
from __future__ import annotations

import sys
from pathlib import Path

# Support direct execution via run-pyside.bat (python src_pyside/main.py).
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QLabel


def build_app(argv: list[str] | None = None) -> QApplication:
    """Return the running QApplication, creating one if needed."""
    return QApplication.instance() or QApplication(argv if argv is not None else [])


def main(argv: list[str] | None = None) -> int:
    app = build_app(argv)
    window = QLabel("Read Aloud — PySide6 scaffold")
    window.setWindowTitle("Read Aloud")
    window.setAlignment(Qt.AlignmentFlag.AlignCenter)
    window.resize(360, 120)
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
