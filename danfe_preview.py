import sys
from PySide6.QtWidgets import QDialog, QVBoxLayout, QTextEdit, QScrollArea, QLabel, QPushButton, QHBoxLayout
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

class DanfePreviewDialog(QDialog):
    def __init__(self, xml_data, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Prévia DANFE")
        self.setModal(True)
        self.resize(900, 700)
        
        layout = QVBoxLayout()
        
        # Gerar conteúdo do DANFE
        danfe_content = self._build_danfe_content(xml_data)
        
        # Área de texto para mostrar o DANFE
        self.text_edit = QTextEdit()
        self.text_edit.setReadOnly(True)
        self.text_edit.setFont(QFont("Courier New", 10))
        self.text_edit.setText(danfe_content)
        
        # Scroll area para o conteúdo
        scroll = QScrollArea()
        scroll.setWidget(self.text_edit)
        scroll.setWidgetResizable(True)
        
        layout.addWidget(scroll)
        
        # Botões
        button_layout = QHBoxLayout()
        close_button = QPushButton("Fechar")
        close_button.clicked.connect(self.accept)
        button_layout.addStretch()
        button_layout.addWidget(close_button)
        
        layout.addLayout(button_layout)
        self.setLayout(layout)
    
    def _build_danfe_content(self, data):
        """Constrói o conteúdo do DANFE em formato texto"""
        cab = data.get('cabecalho', {})
        prods = data.get('produtos', [])
        imps = data.get('impostos', [])
        tot = data.get('totais', {})
        emit = data.get('emitente', {})
        dest = data.get('destinatario', {})
        supl = data.get('suplemento', {})
        
        # Funções auxiliares para formatação
        def _format_brl_number(value):
            try:
                num = float(value) if value else 0
                return f"{num:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
            except:
                return "0,00"
        
        def _format_currency_brl(value):
            try:
                num = float(value) if value else 0
                return f"R$ {num:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
            except:
                return "R$ 0,00"
        
        def fmt(v):
            return _format_brl_number(v)
        def money(v):
            return _format_currency_brl(v)
        
        # Cabeçalho
        content = f"""
NOTA FISCAL ELETRÔNICA - NF-e {cab.get('numero','')} | Série {cab.get('serie','')} | Data: {cab.get('data_emissao','')}
Natureza da Operação: {cab.get('natureza_operacao','')}
{'='*80}

EMITENTE:
{emit.get('nome', cab.get('nome_emitente',''))}
CNPJ: {emit.get('cnpj', cab.get('cnpj_emitente',''))}
IE: {emit.get('ie','')}
Endereço: {emit.get('endereco','')}
Fone: {emit.get('fone','')}
{'='*80}

DESTINATÁRIO:
{dest.get('nome','')}
CNPJ/CPF: {dest.get('cnpj','')}
IE: {dest.get('ie','')}
Endereço: {dest.get('endereco','')}
{'='*80}

ITENS:
"""
        
        # Itens
        for i, prod in enumerate(prods):
            imp = imps[i] if i < len(imps) else {}
            
            # Montar descrição com informações de impostos
            descricao = prod.get('descricao','')
            if imp.get('icms_st') or imp.get('icms_base_st'):
                descricao += f" pIcmsSt={fmt(imp.get('icms_aliquota_st','0'))}% BcIcmsSt={money(imp.get('icms_base_st','0'))} vIcmsSt={money(imp.get('icms_st','0'))}"
            
            content += f"""
Item {i+1}:
Produto: {descricao}
Código: {prod.get('codigo','')}
NCM: {prod.get('ncm','')}
CFOP: {prod.get('cfop','')}
Unidade: {prod.get('unidade','')}
Quantidade: {fmt(prod.get('quantidade',''))}
Valor Unitário: {money(prod.get('valor_unitario',''))}
Valor Total: {money(prod.get('valor_total',''))}
Desconto: {money(prod.get('desconto','0'))}

IMPOSTOS:
ICMS CST: {imp.get('icms_cst','')} | Base: {money(imp.get('icms_base',''))} | Alíquota: {fmt(imp.get('icms_aliquota',''))}% | Valor: {money(imp.get('icms_valor',''))}
ICMS ST: Base: {money(imp.get('icms_base_st',''))} | Valor: {money(imp.get('icms_st',''))}
IPI: Alíquota: {fmt(imp.get('ipi_aliquota',''))}% | Valor: {money(imp.get('ipi_valor',''))}
PIS: Base: {money(imp.get('pis_base',''))} | Alíquota: {fmt(imp.get('pis_aliquota',''))}% | Valor: {money(imp.get('pis_valor',''))}
COFINS: Base: {money(imp.get('cofins_base',''))} | Alíquota: {fmt(imp.get('cofins_aliquota',''))}% | Valor: {money(imp.get('cofins_valor',''))}
{'-'*60}
"""
        
        # Totais
        content += f"""
{'='*80}
TOTAIS:
Valor Total dos Produtos: {money(tot.get('vProd', 0))}
ICMS Total: {money(tot.get('vICMS', 0))}
ICMS ST Total: {money(tot.get('vICMSST', 0))}
IPI Total: {money(tot.get('vIPI', 0))}
PIS Total: {money(tot.get('vPIS', 0))}
COFINS Total: {money(tot.get('vCOFINS', 0))}
Valor do Frete: {money(tot.get('vFrete', 0))}
Valor do Seguro: {money(tot.get('vSeg', 0))}
Desconto: {money(tot.get('vDesc', 0))}
Outras Despesas: {money(tot.get('vOutro', 0))}
Valor Total da Nota: {money(tot.get('vNF', 0))}
{'='*80}

INFORMAÇÕES ADICIONAIS:
Transportadora: {tot.get('transportadora','')}
Dados Adicionais: {supl.get('infAdic','')}
{'='*80}

CHAVE DE ACESSO: {supl.get('chave_acesso','')}
Protocolo de Autorização: {supl.get('protocolo','')} - {cab.get('data_emissao','')} {cab.get('hora_emissao','')}
Consulta de autenticidade: www.nfe.fazenda.gov.br/portal
"""
        
        return content