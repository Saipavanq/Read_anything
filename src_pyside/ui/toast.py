"""Simple, non-focusing toast stack for the PySide6 MVP.

- Bottom‑right anchored, frameless, window‑level flag so it never steals focus.
- Auto‑dismiss after 4 s (configurable).
- `show(text)` and `show_key(key)` public methods.
- `clear()` / `dismiss_all()` to remove all toasts.
"""

from __future__ import annotations

from PySide6.QtCore import Qt, QPoint, QTimer, QSize
from PySide6.QtWidgets import QLabel, QWidget, QVBoxLayout, QGraphicsBlurEffect, QApplication

from src_pyside.messages import get


class _ToastWidget(QWidget):
    """One toast display item with soft blur and auto‑hide."""

    def __init__(self, message: str, parent: QWidget | None = None) -> None:
        super().__init__(parent=parent, flags=Qt.Tool | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)

        # Layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(0)

        label = QLabel(message, self)
        label.setWordWrap(True)
        label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        label.setStyleSheet(
            """
            QLabel {
                background: rgba(30, 30, 30, 230);
                color: #f0f0f0;
                border-radius: 6px;
                font-size: 13px;
                min-height: 24px;
            }
            """
        )

        layout.addWidget(label)

        # Adjust size to content
        label.adjustSize()
        self.setFixedSize(
            QSize(max(label.width() + 24, 200), max(label.height() + 16, 60))
        )

        # Blur background for "glass" effect
        effect = QGraphicsBlurEffect(self)
        effect.setBlurRadius(8)
        self.setGraphicsEffect(effect)

    # Public API -------------------------------------------------------

    def announce(self) -> None:
        """Emit an accessible name for screen‑readers."""
        self.setAccessibleName(self.parent().message() if self.parent() else "")


class ToastHost(QWidget):
    """A small, always‑on-bottom‑right toast notification host.

    Toasts appear one above the other, left‑aligned, and auto‑hide after
    their individual timeout (default 4 s).  The stack never steals focus.
    """

    #: Default display timeout in milliseconds.
    DEFAULT_TIMEOUT = 4_000

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent=parent, flags=Qt.Tool | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_DeleteOnClose)

        # Layout: stack toasts vertically from the bottom
        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(0, 0, 0, 0)
        self._layout.setSpacing(6)
        self._layout.setAlignment(Qt.AlignBottom | Qt.AlignLeft)

        # Stack position (bottom‑right of the parent screen)
        self._screen_geometry = QApplication.primaryScreen().geometry()
        self._stack_offset = 0

        # Active timers: toast widget -> QTimer
        self._timers: dict[QWidget, QTimer] = {}

        # Install event filter so we can position on screen geometry changes
        self.installEventFilter(self)

    # -----------------------------------------------------------------

    # Public API

    def show(self, text: str, timeout: int | None = None) -> QWidget:
        """Show a new toast with *text*.  Returns the created widget."""
        timeout = timeout or self.DEFAULT_TIMEOUT
        widget = _ToastWidget(text, parent=self)
        widget.show()

        # Position: bottom‑right, stack above previous ones
        self._position_toast(widget)
        widget.raise_()

        # Auto‑hide timer
        timer = QTimer(self)
        timer.timeout.connect(widget.close)
        timer.start(timeout)
        self._timers[widget] = timer

        # Keep a reference so we can read the message later (for onboarding etc.)
        widget.message_text = text  # type: ignore[attr-defined]

        return widget

    def show_key(self, key: str, timeout: int | None = None) -> QWidget:
        """Show a toast using the friendly‑message catalogue."""
        from src_pyside.messages import get as _get
        return self.show(_get(key), timeout=timeout)

    def clear(self) -> None:
        """Remove all visible toasts."""
        self.dismiss_all()

    def dismiss_all(self) -> None:
        """Hide and destroy every toast; stop their timers."""
        for widget in list(self._timers.keys()):
            widget.close()
            self._layout.removeWidget(widget)
        self._timers.clear()
        self._stack_offset = 0

    # -----------------------------------------------------------------

    # Positioning helper

    def _position_toast(self, widget: QWidget) -> None:
        """Place *widget* at the bottom‑right, stacking vertically."""
        screen_g = self._screen_geometry
        widget_width = widget.width()
        widget_height = widget.height()

        # Compute x: right‑aligned with 8 px margin
        x = screen_g.right() - widget_width - 8

        # Compute y: bottom‑aligned, pushing up for each existing toast
        y = screen_g.bottom() - widget_height - 8 - self._stack_offset

        # Move up past any existing toasts
        child = self._layout.itemAt(self._layout.count() - 1)
        if child is not None:
            existing = child.widget()
            if existing is not None:
                y = existing.y() - widget_height - 6  # 6 px gap

        widget.move(x, y)

        # Remember the offset for the next toast
        self._stack_offset += widget_height + 6


# ----------------------------------------------------------------------
# Script entry point when the host is used stand‑alone (for quick testing)
# ----------------------------------------------------------------------
if __name__ == "__main__":
    import sys
    app = QApplication(sys.argv)
    host = ToastHost()
    host.show()
    host.show_key("no_selection")
    host.show_key("read_failed")
    sys.exit(app.exec())