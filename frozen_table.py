from PySide6.QtCore import Qt, QEvent, QCoreApplication
from PySide6.QtWidgets import QWidget, QHBoxLayout, QTableView, QAbstractItemView


class FrozenTableWidget(QWidget):
    """
    Widget com duas QTableView sincronizadas:
    - Esquerda: colunas congeladas (ex.: Número NF e Item)
    - Direita: colunas restantes

    Recursos:
    - Rolagem vertical sincronizada (barra e roda do mouse)
    - Seleção de linha sincronizada
    - Largura das colunas congeladas mantém alinhamento
    - API: set_model(model, frozen_columns)
    - Acesso às views: table() (direita), frozen() (esquerda)
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self._frozen_columns = 2
        self._model = None
        self._equal_widths = False
        self._left_stretch = 1
        self._right_stretch = 1

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self._left = QTableView(self)
        self._left.setObjectName("frozen_left")
        self._left.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self._left.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self._left.setEditTriggers(QTableView.NoEditTriggers)
        self._left.setSelectionBehavior(QTableView.SelectRows)
        self._left.setSelectionMode(QTableView.SingleSelection)
        self._left.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
        self._left.setHorizontalScrollMode(QAbstractItemView.ScrollPerPixel)

        divider = QWidget(self)
        divider.setFixedWidth(1)
        divider.setStyleSheet("background: #C8D9F1;")

        self._right = QTableView(self)
        self._right.setObjectName("frozen_right")
        self._right.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
        self._right.setHorizontalScrollMode(QAbstractItemView.ScrollPerPixel)
        self._right.setSelectionBehavior(QTableView.SelectRows)
        self._right.setSelectionMode(QTableView.SingleSelection)

        layout.addWidget(self._left)
        layout.addWidget(divider)
        layout.addWidget(self._right, 1)

        # Encaminhar roda do mouse da esquerda para a direita
        self._left.viewport().installEventFilter(self)

    def eventFilter(self, obj, event):
        if obj is self._left.viewport() and event.type() == QEvent.Type.Wheel:
            QCoreApplication.sendEvent(self._right.viewport(), event)
            return True
        return super().eventFilter(obj, event)

    def set_model(self, model, frozen_columns: int = 2):
        self._model = model
        self._frozen_columns = max(0, frozen_columns)

        self._left.setModel(self._model)
        self._right.setModel(self._model)

        # Mostrar apenas colunas congeladas na esquerda
        col_count = self._model.columnCount()
        for c in range(col_count):
            self._left.setColumnHidden(c, c >= self._frozen_columns)

        # Esconder as colunas congeladas na direita
        for c in range(min(self._frozen_columns, col_count)):
            self._right.setColumnHidden(c, True)

        # Sincronizar barras
        self._right.verticalScrollBar().valueChanged.connect(self._left.verticalScrollBar().setValue)
        self._left.verticalScrollBar().valueChanged.connect(self._right.verticalScrollBar().setValue)
        self._right.verticalScrollBar().rangeChanged.connect(
            lambda a, b: self._left.verticalScrollBar().setRange(a, b)
        )

        # Seleção unificada
        try:
            self._left.setSelectionModel(self._right.selectionModel())
        except Exception:
            pass

        # Ajustar larguras iniciais e conectar redimensionamento
        self.update_frozen_widths()
        self._right.horizontalHeader().sectionResized.connect(
            lambda *_: self.update_frozen_widths()
        )

        # Ajustar alturas de linha com base no conteúdo da direita e manter sincronizado
        try:
            self._right.resizeRowsToContents()
        except Exception:
            pass
        self._sync_all_row_heights()
        try:
            self._right.verticalHeader().sectionResized.connect(self._on_right_row_resized)
            self._left.verticalHeader().sectionResized.connect(self._on_left_row_resized)
        except Exception:
            pass

    def update_frozen_widths(self):
        if self._model is None:
            return
        # Manter alturas de linha iguais
        try:
            self._left.verticalHeader().setDefaultSectionSize(self._right.verticalHeader().defaultSectionSize())
        except Exception:
            pass

        # Ajuste de largura: se equal_widths ativo, não fixa largura da esquerda
        if self._equal_widths:
            # Garantir colunas da esquerda com mesma largura das colunas espelhadas
            col_count = self._model.columnCount()
            for c in range(min(self._frozen_columns, col_count)):
                w = self._right.columnWidth(c)
                if w == 0:
                    w = 140 if c == 0 else 120
                self._left.setColumnWidth(c, w)
            # Remover largura fixa para permitir divisão igual do layout
            try:
                self._left.setMaximumWidth(16777215)
            except Exception:
                pass
        else:
            col_count = self._model.columnCount()
            total = 0
            for c in range(min(self._frozen_columns, col_count)):
                w = self._right.columnWidth(c)
                if w == 0:
                    w = 140 if c == 0 else 120
                self._left.setColumnWidth(c, w)
                total += w
            extra = self._left.verticalHeader().width() + self._left.frameWidth() * 2 + 6
            self._left.setFixedWidth(total + extra)

    def table(self) -> QTableView:
        return self._right

    def frozen(self) -> QTableView:
        return self._left

    def set_equal_widths(self, enabled: bool = True):
        """Configura para que as duas views ocupem larguras iguais no layout."""
        self._equal_widths = bool(enabled)
        layout = self.layout()
        if layout is not None:
            # stretch: esquerda 1, direita 1 para larguras iguais
            try:
                self._left_stretch = 1
                self._right_stretch = 1
                layout.setStretch(0, self._left_stretch)  # left
                layout.setStretch(1, 0)  # divider
                layout.setStretch(2, self._right_stretch)  # right
            except Exception:
                pass
        if self._equal_widths:
            try:
                self._left.setMaximumWidth(16777215)
            except Exception:
                pass
        self.update_frozen_widths()

    # --- Sincronização de alturas de linhas ---
    def _on_right_row_resized(self, row: int, old: int, new: int):
        try:
            if new > 0 and self._left.rowHeight(row) != new:
                self._left.setRowHeight(row, new)
        except Exception:
            pass

    def _on_left_row_resized(self, row: int, old: int, new: int):
        try:
            if new > 0 and self._right.rowHeight(row) != new:
                self._right.setRowHeight(row, new)
        except Exception:
            pass

    def _sync_all_row_heights(self):
        try:
            rows = self._model.rowCount() if self._model is not None else 0
            if rows <= 0:
                return
            default_h = self._right.verticalHeader().defaultSectionSize()
            for r in range(rows):
                h = self._right.rowHeight(r)
                if h <= 0:
                    h = default_h
                self._left.setRowHeight(r, h)
        except Exception:
            pass

    def set_split_ratio(self, left_stretch: int, right_stretch: int):
        """Define a proporção de layout entre esquerda/direita via fatores de stretch.
        Ex.: 3,7 => 30%/70% aproximado.
        """
        self._left_stretch = max(0, int(left_stretch)) or 1
        self._right_stretch = max(0, int(right_stretch)) or 1
        layout = self.layout()
        if layout is not None:
            try:
                layout.setStretch(0, self._left_stretch)  # left
                layout.setStretch(1, 0)                  # divider
                layout.setStretch(2, self._right_stretch) # right
            except Exception:
                pass
        # Para respeitar a proporção, não fixar largura à esquerda
        try:
            self._left.setMaximumWidth(16777215)
        except Exception:
            pass
        # Manter colunas espelhadas com mesmas larguras
        self.update_frozen_widths()


