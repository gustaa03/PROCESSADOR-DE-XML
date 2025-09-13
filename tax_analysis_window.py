#!/usr/bin/env python3
"""
Janela de Resumo de Impostos
Interface gráfica para visualizar resumo geral dos impostos retidos
"""

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QTableWidget, QTableWidgetItem, QLabel,
    QFrame, QHeaderView, QMessageBox
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from tax_calculator import TaxCalculator

class TaxAnalysisWindow(QMainWindow):
    """Janela de resumo de impostos"""
    
    def __init__(self):
        super().__init__()
        self.tax_calculator = TaxCalculator()
        self.processed_data = []
        
        self.setup_ui()
    
    def setup_ui(self):
        """Configura a interface do usuário"""
        self.setWindowTitle("Resumo de Impostos")
        self.resize(1000, 700)
        
        # Widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Layout principal
        main_layout = QVBoxLayout(central_widget)
        
        # Título
        title_label = QLabel("📊 Resumo de Impostos Retidos")
        title_label.setFont(QFont("Arial", 16, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("color: #2c3e50; margin: 10px;")
        main_layout.addWidget(title_label)
        
        # Resumo geral
        self.setup_summary_section()
    
    def setup_summary_section(self):
        """Configura seção de resumo geral"""
        # Layout principal
        main_layout = self.centralWidget().layout()
        
        # Cards de resumo
        summary_frame = QFrame()
        summary_frame.setStyleSheet("QFrame { background-color: #f8f9fa; border-radius: 10px; padding: 15px; margin: 10px; }")
        summary_layout = QHBoxLayout(summary_frame)
        
        # Card ICMS
        self.icms_card = self.create_summary_card("ICMS", "R$ 0,00", "#3498db")
        summary_layout.addWidget(self.icms_card)
        
        # Card IPI
        self.ipi_card = self.create_summary_card("IPI", "R$ 0,00", "#e74c3c")
        summary_layout.addWidget(self.ipi_card)
        
        # Card PIS
        self.pis_card = self.create_summary_card("PIS", "R$ 0,00", "#f39c12")
        summary_layout.addWidget(self.pis_card)
        
        # Card COFINS
        self.cofins_card = self.create_summary_card("COFINS", "R$ 0,00", "#9b59b6")
        summary_layout.addWidget(self.cofins_card)
        
        # Card ST
        self.st_card = self.create_summary_card("ST", "R$ 0,00", "#e67e22")
        summary_layout.addWidget(self.st_card)
        
        # Card Total
        self.total_card = self.create_summary_card("TOTAL", "R$ 0,00", "#27ae60")
        summary_layout.addWidget(self.total_card)
        
        main_layout.addWidget(summary_frame)
        
        # Tabela de notas
        self.notas_table = QTableWidget()
        self.notas_table.setColumnCount(8)
        self.notas_table.setHorizontalHeaderLabels([
            "Nº Nota", "Data", "Emitente", "Valor Total", 
            "ICMS", "IPI", "ST", "Total Impostos"
        ])
        
        # Configurar tabela
        header = self.notas_table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.Stretch)
        
        main_layout.addWidget(QLabel("📋 Notas Processadas:"))
        main_layout.addWidget(self.notas_table)
    
    def create_summary_card(self, title: str, value: str, color: str) -> QFrame:
        """Cria um card de resumo"""
        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background-color: {color};
                border-radius: 8px;
                padding: 15px;
                margin: 5px;
                min-width: 120px;
            }}
        """)
        
        layout = QVBoxLayout(card)
        
        title_label = QLabel(title)
        title_label.setFont(QFont("Arial", 12, QFont.Bold))
        title_label.setStyleSheet("color: white;")
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        value_label = QLabel(value)
        value_label.setFont(QFont("Arial", 14, QFont.Bold))
        value_label.setStyleSheet("color: white;")
        value_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(value_label)
        
        return card
    
    
    def update_summary(self):
        """Atualiza o resumo geral"""
        if not self.processed_data:
            return
        
        # Calcular totais usando dados processados da tabela principal
        total_icms = 0
        total_ipi = 0
        total_pis = 0
        total_cofins = 0
        total_st = 0
        
        for row in self.processed_data:
            try:
                # Usar valores numéricos brutos (sem formatação)
                icms_val = row.get('Valor ICMS', 0)
                ipi_val = row.get('Valor IPI', 0)
                pis_val = row.get('Valor PIS', 0)
                cofins_val = row.get('Valor COFINS', 0)
                st_val = row.get('Valor ICMS ST', 0)
                
                # Converter para float se necessário
                if isinstance(icms_val, str):
                    icms_val = float(icms_val.replace(',', '.')) if icms_val else 0
                if isinstance(ipi_val, str):
                    ipi_val = float(ipi_val.replace(',', '.')) if ipi_val else 0
                if isinstance(pis_val, str):
                    pis_val = float(pis_val.replace(',', '.')) if pis_val else 0
                if isinstance(cofins_val, str):
                    cofins_val = float(cofins_val.replace(',', '.')) if cofins_val else 0
                if isinstance(st_val, str):
                    st_val = float(st_val.replace(',', '.')) if st_val else 0
                
                total_icms += float(icms_val) if icms_val else 0
                total_ipi += float(ipi_val) if ipi_val else 0
                total_pis += float(pis_val) if pis_val else 0
                total_cofins += float(cofins_val) if cofins_val else 0
                total_st += float(st_val) if st_val else 0
                
            except (ValueError, TypeError):
                pass
        
        # Calcular total de impostos
        total_impostos = total_icms + total_ipi + total_pis + total_cofins + total_st
        
        # Atualizar cards
        self._update_card_value(self.icms_card, total_icms)
        self._update_card_value(self.ipi_card, total_ipi)
        self._update_card_value(self.pis_card, total_pis)
        self._update_card_value(self.cofins_card, total_cofins)
        self._update_card_value(self.st_card, total_st)
        self._update_card_value(self.total_card, total_impostos)
    
    def _update_card_value(self, card, value):
        """Atualiza o valor de um card"""
        if card:
            value_label = card.findChildren(QLabel)[1] if len(card.findChildren(QLabel)) > 1 else None
            if value_label:
                value_label.setText(self.tax_calculator.formatar_moeda(value))
    
    def update_notas_table(self):
        """Atualiza tabela de notas"""
        if not self.processed_data:
            return
        
        # Agrupar dados por nota fiscal
        notas_agrupadas = {}
        for row in self.processed_data:
            numero_nf = row.get('Número NF', '')
            if numero_nf not in notas_agrupadas:
                notas_agrupadas[numero_nf] = {
                    'data': row.get('Data de Emissão', ''),
                    'emitente': row.get('Nome Emitente', ''),
                    'valor_total': 0,
                    'icms': 0,
                    'ipi': 0,
                    'pis': 0,
                    'cofins': 0,
                    'st': 0
                }
            
            # Somar valores por nota
            try:
                # Usar valores numéricos brutos
                valor_total = row.get('Valor Total', 0)
                icms = row.get('Valor ICMS', 0)
                ipi = row.get('Valor IPI', 0)
                pis = row.get('Valor PIS', 0)
                cofins = row.get('Valor COFINS', 0)
                st = row.get('Valor ICMS ST', 0)
                
                # Converter para float se necessário
                if isinstance(valor_total, str):
                    valor_total = float(valor_total.replace(',', '.')) if valor_total else 0
                if isinstance(icms, str):
                    icms = float(icms.replace(',', '.')) if icms else 0
                if isinstance(ipi, str):
                    ipi = float(ipi.replace(',', '.')) if ipi else 0
                if isinstance(pis, str):
                    pis = float(pis.replace(',', '.')) if pis else 0
                if isinstance(cofins, str):
                    cofins = float(cofins.replace(',', '.')) if cofins else 0
                if isinstance(st, str):
                    st = float(st.replace(',', '.')) if st else 0
                
                notas_agrupadas[numero_nf]['valor_total'] += float(valor_total) if valor_total else 0
                notas_agrupadas[numero_nf]['icms'] += float(icms) if icms else 0
                notas_agrupadas[numero_nf]['ipi'] += float(ipi) if ipi else 0
                notas_agrupadas[numero_nf]['pis'] += float(pis) if pis else 0
                notas_agrupadas[numero_nf]['cofins'] += float(cofins) if cofins else 0
                notas_agrupadas[numero_nf]['st'] += float(st) if st else 0
            except (ValueError, TypeError):
                pass
        
        # Preencher tabela com dados agrupados
        self.notas_table.setRowCount(len(notas_agrupadas))
        
        for row, (numero_nf, dados) in enumerate(notas_agrupadas.items()):
            self.notas_table.setItem(row, 0, QTableWidgetItem(numero_nf))
            self.notas_table.setItem(row, 1, QTableWidgetItem(dados['data']))
            self.notas_table.setItem(row, 2, QTableWidgetItem(dados['emitente']))
            self.notas_table.setItem(row, 3, QTableWidgetItem(self.tax_calculator.formatar_moeda(dados['valor_total'])))
            self.notas_table.setItem(row, 4, QTableWidgetItem(self.tax_calculator.formatar_moeda(dados['icms'])))
            self.notas_table.setItem(row, 5, QTableWidgetItem(self.tax_calculator.formatar_moeda(dados['ipi'])))
            self.notas_table.setItem(row, 6, QTableWidgetItem(self.tax_calculator.formatar_moeda(dados['st'])))
            
            # Calcular total de impostos da nota
            total_impostos = dados['icms'] + dados['ipi'] + dados['pis'] + dados['cofins'] + dados['st']
            self.notas_table.setItem(row, 7, QTableWidgetItem(self.tax_calculator.formatar_moeda(total_impostos)))
