import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QStandardItemModel, QStandardItem
from frozen_table import FrozenTableWidget


def build_mock_model(rows=200, cols=10):
    model = QStandardItemModel()
    headers = [f"Col {i+1}" for i in range(cols)]
    model.setColumnCount(cols)
    model.setHorizontalHeaderLabels(headers)
    for r in range(rows):
        items = [QStandardItem(f"R{r+1}C{c+1}") for c in range(cols)]
        model.appendRow(items)
    return model


if __name__ == "__main__":
    app = QApplication(sys.argv)
    ft = FrozenTableWidget()
    m = build_mock_model()
    ft.set_model(m, frozen_columns=2)
    ft.resize(900, 600)
    ft.show()
    sys.exit(app.exec())


