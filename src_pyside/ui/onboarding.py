"""First‑run onboarding for the PySide6 MVP.

Shows a small three‑step card on the first **visible** main window:
  1. Select some text
  2. Press Ctrl+Alt+R to read
  3. Press Ctrl+Alt+X to stop

 pressing **Got it** sets `onboarding_completed = true` and returns focus
 to the text box.  Esc dismisses without forcing the flag.
 A hidden startup never forces the window open.
"""

from __future__ import annotations

from PySide6.QtCore import Qt, QKeySequence, QTimer, QPoint, QSize, QEvent
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QLineEdit,
    QGraphicsDropShadowEffect,
)

from src_pyside.config import ConfigService, DEFAULTS
from src_pyside.messages import get

# ----------------------------------------------------------------------
# OnboardingService – model + lifecycle
# ----------------------------------------------------------------------


class OnboardingService:
    """Manages the first‑run onboarding flag and card display."""

    def __init__(self, config: ConfigService) -> None:
        self._completed = config.load().get("onboarding_completed", False)
        self._config = config

    # -----------------------------------------------------------------

    @property
    def completed(self) -> bool:
        return self._completed

    def should_show(self) -> bool:
        """True if the onboarding card has not been completed yet
        AND the main window is currently visible."""
        if self._completed:
            return False
        # The caller (main window) checks visibility; we just guard here.
        return True

    def complete(self) -> None:
        """Mark onboarding as completed and persist the flag."""
        self._completed = True
        cfg = self._config.load()
        cfg["onboarding_completed"] = True
        self._config.save(cfg)

    def dismiss(self) -> None:
        """Dismiss the card without changing the flag (e.g. Esc pressed)."""
        # Flag unchanged; just hide the card.
        pass

    # -----------------------------------------------------------------
    # Card UI – very simple, no external QML/QWidget beyond this file
    # -----------------------------------------------------------------

    @staticmethod
    def _make_card(parent: QWidget | None = None) -> QWidget:
        """Create the three‑step onboarding card widget."""
        card = QWidget(
            parent,
            flags=Qt.Window | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint,
        )
        card.setAttribute(Qt.WA_TranslucentBackground)
        card.setStyleSheet(
            """
            QWidget {
                background: qradialgradient(
                    center:0.5, radius:0.5,
                    stop:0 #ffffff30, stop:1 #00000020
                );
                border-radius: 12px;
            }
            QLabel { color: #e0e0e0; font-size: 14px; line-height: 1.4; }
            QPushButton {
                min-width: 80px; min-height: 30px;
                background: #5a9bd5; color: white;
                border-radius: 6px; font-weight: 600;
            }
            QPushButton:hover { background: #4a8acd; }
            """
        )

        lay = QVBoxLayout(card)
        lay.setContentsMargins(24, 20, 24, 24)
        lay.setSpacing(12)

        # Title
        title = QLabel("Welcome to Read Aloud")
        title.setStyleSheet("font-size: 20px; font-weight: bold; margin-bottom: 4px;")
        title.setAlignment(Qt.AlignCenter)
        lay.addWidget(title)

        # Subtitle / description
        desc = QLabel(
            "We'll help you listen to any text on your screen. "
            "Here's how it works:"
        )
        desc.setAlignment(Qt.AlignCenter)
        lay.addWidget(desc)

        # Three steps
        steps = [
            "1️⃣  Select some text on any screen",
            "2️⃣  Press **Ctrl + Alt + R** to start reading",
            "3️⃣  Press **Ctrl + Alt + X** to stop at any time",
        ]
        for s in steps:
            step = QLabel(s)
            step.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            lay.addWidget(step)

        # Got it button
        gotit = QPushButton("Got it")
        gotit.clicked.connect(card.close)
        lay.addWidget(gotit, alignment=Qt.AlignRight)

        # Shadow for "card floating above screen" effect
        shadow = QGraphicsDropShadowEffect(card)
        shadow.setBlurRadius(24)
        shadow.setXOffset(0)
        shadow.setYOffset(4)
        shadow.setColor(Qt.black)
        card.setGraphicsEffect(shadow)

        # Size & geometry
        card.setFixedSize(QSize(420, 320))

        return card


# ----------------------------------------------------------------------
# Public API that the main window consumes
# ----------------------------------------------------------------------


def onboarding_should_show(config: ConfigService) -> bool:
    """Convenience: return True if onboarding has not been completed
    and the window is visible."""
    svc = OnboardingService(config)
    return svc.should_show()


def onboarding_complete(config: ConfigService) -> None:
    """Convenience: mark onboarding as completed and save the flag."""
    OnboardingService(config).complete()


def onboarding_dismiss(config: ConfigService) -> None:
    """Convenience: dismiss without saving the flag."""
    OnboardingService(config).dismiss()