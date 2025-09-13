"""
MainWindow - Interface Principal do Processador de XMLs NFe/CTe
"""

import os
from typing import Dict, List, Any
import xml.etree.ElementTree as ET

from PySide6.QtCore import Qt, QEvent, QCoreApplication
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QFileDialog,
    QMessageBox,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QLabel,
    QListWidget,
    QTableView,
    QStatusBar,
    QProgressBar,
    QDialog,
    QTabWidget,
    QCheckBox,
    QScrollArea,
    QApplication,
    QAbstractItemView,
)
from PySide6.QtGui import QStandardItemModel, QStandardItem

# Módulos locais
from xml_parser import XMLParser
from data_processor import DataProcessor
from export_manager import ExportManager
from danfe_preview import DanfePreviewDialog
from tax_analysis_window import TaxAnalysisWindow
import danfe_completo
from frozen_table import FrozenTableWidget

# Tema ativo ("blue" | "beige")
THEME = "blue"

PALETTES = {
    "blue": {
        "bg": "#EEF5FF",          
        "text": "#243447",
        "heading": "#1F3A5F",
        "border": "#C8D9F1",
        "hover": "#E3EEFF",
        "pressed": "#D7E7FF",
        "header_bg": "#E7F0FF",
        "progress": "#6EB3FF",
        "card_heading": "#1F3A5F",
        "card_text": "#2F4B6E",
        "card_border": "#C8D9F1"
    },
    "beige": {
        "bg": "#FEFCF7",
        "text": "#3A2F2A",
        "heading": "#2F2A24",
        "border": "#EADFCF",
        "hover": "#F8F4EC",
        "pressed": "#F2EAD9",
        "header_bg": "#F6F1E6",
        "progress": "#F2C97D",
        "card_heading": "#2F2A24",
        "card_text": "#4A4038",
        "card_border": "#EADFCF"
    }
}
ACTIVE_PALETTE = PALETTES[THEME]


def apply_light_soft_palette(app: QApplication, theme: str = THEME):
    """Aplica tema claro e suave à aplicação"""
    p = PALETTES.get(theme, PALETTES["blue"])
    app.setStyle("Fusion")
    app.setStyleSheet(
        f"""
        QWidget {{ background-color: {p['bg']}; color: {p['text']}; font-family: Segoe UI, Roboto, Arial; font-size: 11pt; }}
        QMainWindow {{ background-color: {p['bg']}; }}
        QPushButton {{ background: #FFFFFF; border: 1px solid {p['border']}; border-radius: 10px; padding: 8px 14px; }}
        QPushButton:hover {{ background: {p['hover']}; }}
        QPushButton:pressed {{ background: {p['pressed']}; }}
        QLabel[heading="true"] {{ font-size: 18pt; font-weight: 600; color: {p['heading']}; }}
        QStatusBar {{ background: #FFFFFF; border-top: 1px solid {p['border']}; }}
        QProgressBar {{ background: {p['hover']}; border: 1px solid {p['border']}; border-radius: 8px; color: {p['heading']}; text-align: center; }}
        QProgressBar::chunk {{ background-color: {p['progress']}; border-radius: 8px; }}
        QListWidget {{ background: #FFFFFF; border: 1px solid {p['border']}; border-radius: 10px; }}
        QTableView {{ background: #FFFFFF; gridline-color: {p['border']}; border: 1px solid {p['border']}; border-radius: 10px; }}
        QHeaderView::section {{ background: {p['header_bg']}; padding: 8px; border: 1px solid {p['border']}; }}
        QTabBar::tab {{ background: #FFFFFF; border: 1px solid {p['border']}; border-bottom: none; padding: 8px 14px; border-top-left-radius: 10px; border-top-right-radius: 10px; }}
        QTabBar::tab:selected {{ background: {p['hover']}; }}
        QScrollArea {{ border: none; }}
        QCheckBox {{ padding: 4px; }}
        """
    )


def _format_brl_number(value: Any, decimals: int = 2) -> str:
    try:
        x = float(str(value).replace(',', '.'))
        s = f"{x:,.{decimals}f}"
        return s.replace(',', 'X').replace('.', ',').replace('X', '.')
    except Exception:
        return str(value)


def _format_currency_brl(value: Any) -> str:
    return f"R$ {_format_brl_number(value, 2)}"


def _format_percent_brl(value: Any) -> str:
    try:
        x = float(str(value).replace(',', '.'))
        s = _format_brl_number(x, 2)
        return f"{s}%"
    except Exception:
        v = str(value)
        return v if v.endswith('%') else f"{v}%"


class FieldSelectionDialog(QDialog):
    def __init__(self, xml_parser: XMLParser, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Seleção de Campos")
        self.resize(820, 700)
        self.xml_parser = xml_parser
        self.selected_by_category: Dict[str, List[str]] = {}

        layout = QVBoxLayout(self)
        title = QLabel("Selecione os campos desejados")
        title.setProperty("heading", True)
        layout.addWidget(title)

        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        field_names = {
            'numero': 'Número da NF',
            'serie': 'Série',
            'data_emissao': 'Data de Emissão',
            'cnpj_emitente': 'CNPJ Emitente',
            'nome_emitente': 'Nome Emitente',
            'codigo': 'Código do Produto',
            'descricao': 'Descrição do Produto',
            'ncm': 'NCM',
            'cfop': 'CFOP',
            'unidade': 'Unidade',
            'quantidade': 'Quantidade',
            'valor_unitario': 'Valor Unitário',
            'valor_total': 'Valor Total',
            'icms_cst': 'CST ICMS',
            'icms_base': 'Base ICMS',
            'icms_base_st': 'Base ICMS ST',
            'icms_aliquota': 'Alíquota ICMS (%)',
            'icms_valor': 'Valor ICMS',
            'icms_st': 'Valor ICMS ST',
            'ipi_aliquota': 'Alíquota IPI (%)',
            'ipi_valor': 'Valor IPI',
            'pis_base': 'Base PIS',
            'pis_aliquota': 'Alíquota PIS (%)',
            'pis_valor': 'Valor PIS',
            'cofins_base': 'Base COFINS',
            'cofins_aliquota': 'Alíquota COFINS (%)',
            'cofins_valor': 'Valor COFINS'
        }
        
        available_fields = self.xml_parser.get_available_fields()
        self._checkboxes: Dict[str, Dict[str, QCheckBox]] = {}
        for category, fields in available_fields.items():
            page = QWidget()
            v = QVBoxLayout(page)

            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            inner = QWidget()
            inner_layout = QVBoxLayout(inner)

            self._checkboxes[category] = {}
            for field in fields:
                cb = QCheckBox(field_names.get(field, field.replace('_', ' ').title()))
                inner_layout.addWidget(cb)
                self._checkboxes[category][field] = cb

            inner_layout.addStretch(1)
            scroll.setWidget(inner)
            v.addWidget(scroll)
            self.tabs.addTab(page, category.title())

        actions = QHBoxLayout()
        btn_all = QPushButton("Selecionar Todos")
        btn_clear = QPushButton("Limpar Seleção")
        btn_ok = QPushButton("Confirmar Seleção")
        actions.addWidget(btn_all)
        actions.addWidget(btn_clear)
        actions.addStretch(1)
        actions.addWidget(btn_ok)
        layout.addLayout(actions)

        btn_all.clicked.connect(self._on_select_all)
        btn_clear.clicked.connect(self._on_clear_all)
        btn_ok.clicked.connect(self.accept)

    def _on_select_all(self):
        for boxes in self._checkboxes.values():
            for cb in boxes.values():
                cb.setChecked(True)

    def _on_clear_all(self):
        for boxes in self._checkboxes.values():
            for cb in boxes.values():
                cb.setChecked(False)

    def get_selected_fields(self) -> Dict[str, List[str]]:
        result: Dict[str, List[str]] = {}
        for category, boxes in self._checkboxes.items():
            result[category] = [field for field, cb in boxes.items() if cb.isChecked()]
        return result


class DetailDialog(QDialog):
    def __init__(self, xml_data: Dict[str, Any], item_num: str, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Detalhes do Item {item_num} - NF {xml_data.get('cabecalho', {}).get('numero', '')}")
        self.resize(860, 640)

        layout = QVBoxLayout(self)
        title = QLabel(f"Detalhes do Item {item_num}")
        title.setProperty("heading", True)
        layout.addWidget(title)

        tabs = QTabWidget()
        layout.addWidget(tabs, 1)

        # Aba Informações Gerais
        tab_general = QWidget()
        vg = QVBoxLayout(tab_general)
        vg.addWidget(self._build_kv_scroll([
            ("Número da NF", xml_data.get('cabecalho', {}).get('numero', '')),
            ("Série", xml_data.get('cabecalho', {}).get('serie', '')),
            ("Data de Emissão", xml_data.get('cabecalho', {}).get('data_emissao', '')),
            ("CNPJ Emitente", xml_data.get('cabecalho', {}).get('cnpj_emitente', '')),
            ("Nome Emitente", xml_data.get('cabecalho', {}).get('nome_emitente', '')),
            ("Item", item_num),
        ]))
        tabs.addTab(tab_general, "Informações Gerais")

        # Aba Produto
        tab_prod = QWidget()
        vp = QVBoxLayout(tab_prod)
        produtos = xml_data.get('produtos', [])
        idx = max(0, int(item_num) - 1) if item_num.isdigit() else 0
        if 0 <= idx < len(produtos):
            prod = produtos[idx]
            vp.addWidget(self._build_kv_scroll([
                ("Código", prod.get('codigo', '')),
                ("Descrição", prod.get('descricao', '')),
                ("NCM", prod.get('ncm', '')),
                ("CFOP", prod.get('cfop', '')),
                ("Unidade", prod.get('unidade', '')),
                ("Quantidade", _format_brl_number(prod.get('quantidade', ''))),
                ("Valor Unitário", _format_currency_brl(prod.get('valor_unitario', '')))
                ,
                ("Valor Total", _format_currency_brl(prod.get('valor_total', '')))
            ]))
        else:
            vp.addWidget(QLabel("Produto não encontrado"))
        tabs.addTab(tab_prod, "Produto")

        # Aba Impostos
        tab_tax = QWidget()
        vt = QVBoxLayout(tab_tax)
        impostos = xml_data.get('impostos', [])
        if 0 <= idx < len(impostos):
            imp = impostos[idx]
            vt.addWidget(self._build_kv_scroll([
                # ICMS
                ("CST ICMS", imp.get('icms_cst', '')),
                ("Base ICMS", _format_currency_brl(imp.get('icms_base', ''))),
                ("Alíquota ICMS", _format_percent_brl(imp.get('icms_aliquota', ''))),
                ("Valor ICMS", _format_currency_brl(imp.get('icms_valor', ''))),
                # ICMS ST
                ("Base ICMS ST", _format_currency_brl(imp.get('icms_base_st', ''))),
                ("Valor ICMS ST", _format_currency_brl(imp.get('icms_st', ''))),
                # IPI
                ("Alíquota IPI", _format_percent_brl(imp.get('ipi_aliquota', ''))),
                ("Valor IPI", _format_currency_brl(imp.get('ipi_valor', ''))),
                # PIS
                ("Base PIS", _format_currency_brl(imp.get('pis_base', ''))),
                ("Alíquota PIS", _format_percent_brl(imp.get('pis_aliquota', ''))),
                ("Valor PIS", _format_currency_brl(imp.get('pis_valor', ''))),
                # COFINS
                ("Base COFINS", _format_currency_brl(imp.get('cofins_base', ''))),
                ("Alíquota COFINS", _format_percent_brl(imp.get('cofins_aliquota', ''))),
                ("Valor COFINS", _format_currency_brl(imp.get('cofins_valor', '')))
            ]))
        else:
            vt.addWidget(QLabel("Impostos não encontrados"))
        tabs.addTab(tab_tax, "Impostos")

        # Botões
        actions = QHBoxLayout()
        btn_close = QPushButton("Fechar")
        btn_close.clicked.connect(self.accept)
        actions.addStretch(1)
        actions.addWidget(btn_close)
        layout.addLayout(actions)

    def _build_kv_scroll(self, pairs: List[tuple]) -> QScrollArea:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        inner = QWidget()
        v = QVBoxLayout(inner)
        v.setSpacing(12)
        for label, value in pairs:
            box = QWidget()
            box.setStyleSheet(f"background:#FFFFFF;border:1px solid {ACTIVE_PALETTE['card_border']};border-radius:12px;padding:10px;")
            h = QVBoxLayout(box)
            h.setContentsMargins(10, 10, 10, 10)
            title = QLabel(str(label))
            title.setProperty("heading", False)
            title.setStyleSheet(f"font-weight:600;font-size:12pt;color:{ACTIVE_PALETTE['card_heading']};margin:0 0 4px 0;")
            val = QLabel(str(value))
            val.setWordWrap(True)
            val.setStyleSheet(f"font-size:11pt;color:{ACTIVE_PALETTE['card_text']};margin:0;")
            h.addWidget(title)
            h.addWidget(val)
            v.addWidget(box)
        v.addStretch(1)
        scroll.setWidget(inner)
        return scroll


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Processador de XMLs")
        self.resize(1280, 840)

        # Estado
        self.xml_parser = XMLParser()
        self.data_processor = DataProcessor()
        self.export_manager = ExportManager()
        self.xml_files: List[str] = []
        self.xml_data_list: List[Dict[str, Any]] = []
        self.processed_data: List[Dict[str, Any]] = []

        # UI principal
        self._build_ui()
        self._build_menu()

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)

        root = QVBoxLayout(central)

        title = QLabel("Processador de XMLs")
        title.setProperty("heading", True)
        root.addWidget(title)

        # Ações primárias
        actions = QHBoxLayout()
        self.btn_load = QPushButton("Carregar XML(s)")
        self.btn_select = QPushButton("Selecionar Campos")
        self.btn_process = QPushButton("Processar")
        self.btn_export = QPushButton("Exportar")
        self.btn_tax_analysis = QPushButton("🧮 Cálculo de Impostos")
        actions.addWidget(self.btn_load)
        actions.addWidget(self.btn_select)
        actions.addWidget(self.btn_process)
        actions.addWidget(self.btn_export)
        actions.addWidget(self.btn_tax_analysis)
        actions.addStretch(1)
        root.addLayout(actions)

        self.btn_select.setEnabled(False)
        self.btn_process.setEnabled(False)
        self.btn_export.setEnabled(False)
        self.btn_tax_analysis.setEnabled(False)

        # Arquivos carregados
        root.addWidget(QLabel("Arquivos XML Carregados:"))
        self.files_list = QListWidget()
        root.addWidget(self.files_list)

        # Resultados (área da tabela, com colunas congeladas)
        root.addWidget(QLabel("Resultados:"))
        self.frozen_table = FrozenTableWidget(self)
        # Proporção 30/70 entre esquerda (fixa) e direita (principal)
        self.frozen_table.set_split_ratio(3, 7)
        root.addWidget(self.frozen_table, 1)
        # Views de acesso
        self.table = self.frozen_table.table()
        self.frozen = self.frozen_table.frozen()

        self.model = QStandardItemModel(self)
        self.table.setModel(self.model)
        # Melhorar experiência de rolagem
        self.table.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
        self.table.setHorizontalScrollMode(QAbstractItemView.ScrollPerPixel)
        self.table.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        try:
            self.table.verticalScrollBar().setSingleStep(24)
        except Exception:
            pass
        # Garantir altura de linha consistente
        try:
            self.table.verticalHeader().setDefaultSectionSize(28)
        except Exception:
            pass
        # Não definir o modelo da tabela congelada aqui - será feito ao aplicar no componente
        self.table.doubleClicked.connect(self._on_row_double_clicked)
        self.frozen.doubleClicked.connect(self._on_row_double_clicked)
        self.frozen.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
        self.frozen.setHorizontalScrollMode(QAbstractItemView.ScrollPerPixel)

        # Status bar
        sb = QStatusBar()
        self.setStatusBar(sb)
        self.status_label = QLabel("Pronto")
        self.progress = QProgressBar()
        self.progress.setVisible(False)
        sb.addWidget(self.status_label, 1)
        sb.addPermanentWidget(self.progress)

        # Conexões
        self.btn_load.clicked.connect(self._load_xml_files)
        self.btn_select.clicked.connect(self._show_field_selection)
        self.btn_process.clicked.connect(self._process_xmls)
        self.btn_export.clicked.connect(self._export_data)
        self.btn_tax_analysis.clicked.connect(self._show_tax_analysis)

    def _build_menu(self):
        file_menu = self.menuBar().addMenu("Arquivo")
        act_open = QAction("Carregar XML(s)", self)
        act_export = QAction("Exportar", self)
        act_exit = QAction("Sair", self)
        act_open.triggered.connect(self._load_xml_files)
        act_export.triggered.connect(self._export_data)
        act_exit.triggered.connect(self.close)
        file_menu.addAction(act_open)
        file_menu.addAction(act_export)
        file_menu.addSeparator()
        file_menu.addAction(act_exit)

    # Fluxo
    def _load_xml_files(self):
        files, _ = QFileDialog.getOpenFileNames(self, "Selecionar arquivos XML", "", "XML (*.xml)")
        if files:
            self.xml_files = files
            self.files_list.clear()
            for fp in files:
                self.files_list.addItem(os.path.basename(fp))
            self.btn_select.setEnabled(True)
            self._set_status(f"{len(files)} arquivo(s) carregado(s)")

    def _show_field_selection(self):
        dlg = FieldSelectionDialog(self.xml_parser, self)
        if dlg.exec() == QDialog.Accepted:
            selected = dlg.get_selected_fields()
            self.data_processor.set_selected_fields(selected)
            self.btn_process.setEnabled(True)
            self._set_status("Campos selecionados. Pronto para processar.")

    def _process_xmls(self):
        if not self.xml_files:
            QMessageBox.warning(self, "Aviso", "Nenhum arquivo XML carregado!")
            return
        try:
            self._set_status("Processando XMLs...")
            self._show_progress(0)
            
            self.xml_data_list = []
            total = len(self.xml_files)
            for i, fp in enumerate(self.xml_files):
                data = self.xml_parser.parse_xml(fp)
                self.xml_data_list.append(data)
                self._show_progress((i + 1) / total)

            self.processed_data = self.data_processor.process_multiple_xmls(self.xml_data_list)
            self._update_table()
            self.btn_export.setEnabled(True)
            self.btn_tax_analysis.setEnabled(True)
            self._hide_progress()
            self._set_status(f"Processamento concluído. {len(self.processed_data)} registros processados.")
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao processar XMLs: {str(e)}")
            self._hide_progress()
            self._set_status("Erro no processamento")

    def _update_table(self):
        self.model.clear()
        if not self.processed_data:
            return
        
        # Definir colunas com ordem preferida
        row_keys: List[str] = list(self.processed_data[0].keys())
        preferred_order = [
            # Identificação
            'Número NF', 'Item',
            # Cabeçalho
            'Série', 'Data de Emissão', 'CNPJ Emitente', 'Nome Emitente',
            # Produto
            'Código do Produto', 'Descrição do Produto', 'NCM', 'CFOP', 'Unidade', 'Quantidade',
            'Valor Unitário', 'Valor Total',
            # ICMS
            'Base ICMS', 'Alíquota ICMS (%)', 'Valor ICMS',
            # ICMS ST
            'Base ICMS ST', 'Valor ICMS ST',
            # IPI
            'Alíquota IPI (%)', 'Valor IPI',
            # PIS
            'Base PIS', 'Alíquota PIS (%)', 'Valor PIS',
            # COFINS
            'Base COFINS', 'Alíquota COFINS (%)', 'Valor COFINS',
        ]
        # Monta colunas respeitando a ordem preferida e incluindo quaisquer outras no final
        columns: List[str] = [c for c in preferred_order if c in row_keys]
        remaining = [c for c in row_keys if c not in columns]
        columns.extend(remaining)
        self.model.setColumnCount(len(columns))
        self.model.setHorizontalHeaderLabels(columns)

        # Colunas monetárias a formatar (nomes amigáveis)
        money_headers = set([
            'Valor Unitário', 'Valor Total', 'Valor ICMS', 'Valor ICMS ST',
            'Valor IPI', 'Valor PIS', 'Valor COFINS', 'Base ICMS', 'Base ICMS ST',
            'Base PIS', 'Base COFINS'
        ])

        # Colunas percentuais a formatar
        percent_headers = set([
            'Alíquota ICMS (%)', 'Alíquota IPI (%)', 'Alíquota PIS (%)', 'Alíquota COFINS (%)'
        ])

        for row in self.processed_data:
            formatted_values = []
            for col in columns:
                value = row.get(col, "")
                if col in money_headers:
                    display = _format_currency_brl(value)
                elif col in percent_headers:
                    display = _format_percent_brl(value)
                else:
                    display = str(value)
                formatted_values.append(QStandardItem(display))
            items = formatted_values
            for it in items:
                it.setEditable(False)
            self.model.appendRow(items)

        self.table.resizeColumnsToContents()
        try:
            self.table.resizeRowsToContents()
        except Exception:
            pass
        # Forçar atualização de geometria e repaint para evitar "travamento" até redimensionar janela
        self.table.updateGeometry()
        self.table.viewport().update()
        self.frozen.updateGeometry()
        self.frozen.viewport().update()
        
        # Aplicar modelo ao componente FrozenTable (2 colunas fixas: Número NF, Item)
        from PySide6.QtWidgets import QApplication
        QApplication.processEvents()
        self._apply_model_to_frozen()

        # Garantir que modos de rolagem e políticas estejam corretos após atualização
        try:
            from PySide6.QtWidgets import QAbstractItemView
            self.table.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
            self.frozen.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
        except Exception:
            pass

    def _on_row_double_clicked(self, index):
        if not index.isValid():
            return
        row = index.row()
        col = index.column()
        
        # Descobre as colunas de interesse
        headers = [self.model.headerData(i, Qt.Horizontal) for i in range(self.model.columnCount())]
        try:
            col_num_nf = headers.index('Número NF') if 'Número NF' in headers else -1
            col_item = headers.index('Item') if 'Item' in headers else -1
        except ValueError:
            col_num_nf = -1
            col_item = -1
        
        if col_num_nf == -1:
            return
            
        numero_nf = self.model.item(row, col_num_nf).text() if self.model.item(row, col_num_nf) else ''
        if not numero_nf:
            return
            
        # Localiza XML correspondente
        xml_data = None
        for data in self.xml_data_list:
            if data.get('cabecalho', {}).get('numero') == numero_nf:
                xml_data = data
                break
        if not xml_data:
            return
            
        # Se o duplo clique foi na coluna Número NF, abre DANFE. Caso contrário abre detalhe do item
        if col == col_num_nf:
            # Usar a DANFE completa
            try:
                # Encontrar o arquivo XML correspondente baseado no número da NF
                xml_file = None
                for file_path in self.xml_files:
                    try:
                        # Tentar ler o XML para verificar o número da NF
                        tree = ET.parse(file_path)
                        root = tree.getroot()
                        
                        # Tentar diferentes namespaces
                        namespaces = [
                            {"nfe": "http://www.portalfiscal.inf.br/nfe"},
                            {"": "http://www.portalfiscal.inf.br/nfe"},
                            {}
                        ]
                        
                        nf_numero = None
                        for ns in namespaces:
                            try:
                                if ns:
                                    ide = root.find(".//nfe:ide", ns)
                                    if ide is not None:
                                        nf_numero = ide.findtext("nfe:nNF", namespaces=ns)
                                else:
                                    ide = root.find(".//ide")
                                    if ide is not None:
                                        nf_numero = ide.findtext("nNF")
                                if nf_numero:
                                    break
                            except:
                                continue
                        
                        if nf_numero == numero_nf:
                            xml_file = file_path
                            break
                    except:
                        continue
                
                if xml_file and os.path.exists(xml_file):
                    try:
                        # Usar a função ler_nfe do danfe_completo.py para extrair dados
                        nota_data = danfe_completo.ler_nfe(xml_file)
                        
                        # Criar e mostrar a DANFE completa
                        danfe_viewer = danfe_completo.DANFEViewer(nota_data)
                        danfe_viewer.setAttribute(Qt.WA_DeleteOnClose, False)  # Não deletar ao fechar
                        danfe_viewer.setWindowModality(Qt.NonModal)  # Não modal
                        danfe_viewer.show()
                        danfe_viewer.raise_()  # Trazer para frente
                        danfe_viewer.activateWindow()  # Ativar janela
                        
                        # Manter referência para evitar garbage collection
                        self.danfe_viewer = danfe_viewer
                    except Exception as e:
                        # Fallback para o dialog simples
                        dlg = DanfePreviewDialog(xml_data, self)
                        dlg.exec()
                else:
                    # Fallback para o dialog simples se arquivo não encontrado
                    dlg = DanfePreviewDialog(xml_data, self)
                    dlg.exec()
            except Exception as e:
                # Em caso de erro, usar fallback
                dlg = DanfePreviewDialog(xml_data, self)
                dlg.exec()
            return
        
        if col_item == -1:
            return
        item_num = self.model.item(row, col_item).text() if self.model.item(row, col_item) else ''
        if not item_num:
            return
        dlg = DetailDialog(xml_data, item_num, self)
        dlg.exec()

    def _apply_model_to_frozen(self):
        """Aplica o modelo ao FrozenTableWidget e configura colunas fixas."""
        frozen_columns = 2 if self.model.columnCount() >= 2 else self.model.columnCount()
        self.frozen_table.set_model(self.model, frozen_columns=frozen_columns)

    # Removidos métodos antigos de configuração manual das colunas congeladas

    def _update_frozen_width(self):
        try:
            self.frozen_table.update_frozen_widths()
        except Exception:
            pass

    def resizeEvent(self, event):
        # Mantém a largura da área congelada consistente após redimensionamentos
        try:
            self._update_frozen_width()
        except Exception:
            pass
        return super().resizeEvent(event)

    def _export_data(self):
        if not self.processed_data:
            QMessageBox.warning(self, "Aviso", "Nenhum dado para exportar!")
            return
        if not self.export_manager.validate_export_data(self.processed_data):
            QMessageBox.critical(self, "Erro", "Dados inválidos para exportação!")
            return
        path, _ = QFileDialog.getSaveFileName(self, "Salvar como Excel", "", "Excel (*.xlsx)")
        if path:
            ok = self.export_manager.export_to_excel(self.processed_data, path)
            if ok:
                QMessageBox.information(self, "Sucesso", f"Dados exportados para {path}")
                self._set_status(f"Dados exportados: {path}")
            else:
                QMessageBox.critical(self, "Erro", "Erro ao exportar dados!")

    # Utilidades UI
    def _set_status(self, msg: str):
        self.status_label.setText(msg)

    def _show_progress(self, value: float):
        self.progress.setVisible(True)
        self.progress.setValue(int(value * 100))

    def _hide_progress(self):
        self.progress.setVisible(False)

    def _show_tax_analysis(self):
        """Abre a janela de análise de impostos"""
        if not self.xml_data_list:
            QMessageBox.warning(self, "Aviso", "Nenhum XML processado! Processe os XMLs primeiro.")
            return
        
        try:
            # Criar e mostrar a janela de análise de impostos
            tax_window = TaxAnalysisWindow()
            
            # Passar os dados processados da tabela principal para a janela
            tax_window.processed_data = self.processed_data.copy()
            
            # Atualizar a interface com os dados
            tax_window.update_summary()
            tax_window.update_notas_table()
            
            # Configurar título da janela com informações do sistema
            total_notas = len(self.xml_data_list)
            tax_window.setWindowTitle(f"Análise de Impostos - {total_notas} Nota(s) Processada(s)")
            
            # Mostrar a janela
            tax_window.show()
            tax_window.raise_()
            tax_window.activateWindow()
            
            # Manter referência para evitar garbage collection
            self.tax_window = tax_window
            
            self._set_status(f"Análise de impostos aberta - {total_notas} nota(s)")
            
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao abrir análise de impostos: {str(e)}")
            self._set_status("Erro ao abrir análise de impostos")
