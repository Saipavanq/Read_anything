"""Activity tab widget for the PySide6 MVP.

Displays a scrollable list of recent activity entries (read starts, stops,
voice commands, etc.).  Very lightweight – just a QScrollArea with a
dynamic QVBoxLayout of QLabel entries.
"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QScrollArea


class ActivityWidget(QWidget):
    """Widget shown on the **Activity** tab."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent=parent)
        self.setStyleSheet(
            """
            QWidget {
                background: #1e1e1e;
                color: #f0f0f0;
            }
            QLabel {
                line-height: 1.4;
                margin: 2px 0;
            }
            """
        )

        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)

        # Scroll area that holds the entries
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setStyleSheet(
            """
            QScrollArea {
                border: none;
                background: #1e1e1e;
            }
            QScrollBar:vertical {
                background: #333333;
                width: 8px;
                margin: 0px;
            }
            """
        )

        # Content widget
        self.content = QWidget()
        self.content_layout = QVBoxLayout(self.content)
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        self.content_layout.setSpacing(6)

        self.scroll.setWidget(self.content)
        lay.addWidget(self.scroll)

        # Internal entry list
        self._entries: list[QLabel] = []

    # -----------------------------------------------------------------
    # Public API
    # -----------------------------------------------------------------

    def add_entry(self, text: str) -> None:
        """Add a new activity entry (e.g. 'Read started', 'Voice command')."""
        label = QLabel(text)
        label.setStyleSheet(
            """
            QLabel {
                background: #333333;
                color: #aaaaaa;
                border-radius: 4px;
                padding: 4px 8px;
                font-size: 12px;
            }
            """
        )
        self.content_layout.addWidget(label)
        self._entries.append(label)
        # Keep scroll at bottom
        QTimer.singleShot(0, self.scroll.ensureVisible label, 0, 0)

    def clear(self) -> None:
        """Remove all entries."""
        for label in self._entries:
            label.deleteLater()
        self._entries.clear()
        self.content_layout.deleteLater()
        self.content_layout = QVBoxLayout(self.content)
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        self.content_layout.setSpacing(6)
        self.scroll.setWidget(self.content)