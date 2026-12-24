"""Tables à sélection unique et sélecteur filtrable pour l'éditeur Qt."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractItemView, QDialog, QDialogButtonBox, QHeaderView, QHBoxLayout, QLineEdit,
    QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)


class Entries(QWidget):
    def __init__(self):
        super().__init__()
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.filter = QLineEdit()
        self.filter.textChanged.connect(self._filter)
        self.table = QTableWidget()
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().hide()
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.layout.addWidget(self.filter)
        self.layout.addWidget(self.table, 1)
        self.actions = QHBoxLayout()
        self.actions.addStretch(1)
        self.layout.addLayout(self.actions)

    def button(self, text, callback):
        button = QPushButton(text)
        button.clicked.connect(callback)
        self.actions.insertWidget(self.actions.count() - 1, button)
        return button

    def fill(self, headings, rows):
        previous = self.selected()
        rows = list(rows)
        self.table.clear()
        self.table.setColumnCount(len(headings))
        self.table.setHorizontalHeaderLabels(headings)
        self.table.setRowCount(len(rows))
        self.table.setUpdatesEnabled(False)
        for row, (key, values) in enumerate(rows):
            for col, value in enumerate(values):
                cell = QTableWidgetItem(str(value))
                cell.setData(Qt.ItemDataRole.UserRole, key)
                self.table.setItem(row, col, cell)
            if previous is not None and key == previous:
                self.table.selectRow(row)
        self._filter(self.filter.text())
        self.table.setUpdatesEnabled(True)

    def selected(self):
        item = self.table.currentItem()
        if item is not None and not self.table.isRowHidden(item.row()):
            return item.data(Qt.ItemDataRole.UserRole)
        return None

    def _filter(self, text):
        query = text.casefold().split()
        for row in range(self.table.rowCount()):
            content = " ".join(self.table.item(row, column).text() for column in range(self.table.columnCount()))
            self.table.setRowHidden(row, any(word not in content.casefold() for word in query))


def choose(parent, title, headings, rows, placeholder):
    dialog = QDialog(parent)
    dialog.setWindowTitle(title)
    dialog.resize(640, 495)
    layout = QVBoxLayout(dialog)
    entries = Entries()
    entries.filter.setPlaceholderText(placeholder)
    entries.fill(headings, rows)
    entries.table.cellDoubleClicked.connect(dialog.accept)
    layout.addWidget(entries)
    buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
    buttons.accepted.connect(dialog.accept)
    buttons.rejected.connect(dialog.reject)
    layout.addWidget(buttons)
    entries.filter.setFocus()
    return entries.selected() if dialog.exec() == QDialog.DialogCode.Accepted else None
