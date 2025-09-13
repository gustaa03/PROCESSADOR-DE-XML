import sys
import io
import xml.etree.ElementTree as ET
from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QFrame, QScrollArea, QTableWidget, QTableWidgetItem
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap, QFont

# ------------------------
# Funções auxiliares
# ------------------------
def quebrar_linha(texto, tamanho=100):
    """Quebra texto em linhas de tamanho máximo 'tamanho'"""
    if not texto:
        return ""
    linhas = []
    while len(texto) > tamanho:
        corte = texto.rfind(" ", 0, tamanho)
        if corte == -1:
            corte = tamanho
        linhas.append(texto[:corte])
        texto = texto[corte:].lstrip()
    linhas.append(texto)
    return "\n".join(linhas)

def formatar_moeda(valor):
    try:
        num = float(valor) if valor else 0
        return f"R$ {num:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except:
        return "R$ 0,00"

def formatar_numero(valor):
    try:
        num = float(valor) if valor else 0
        return f"{num:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except:
        return "0,00"

def formatar_data(data):
    if not data or data == "N/A":
        return "N/A"
    try:
        # Formato: 2025-06-13T16:28:27-03:00
        if 'T' in data:
            data_part = data.split('T')[0]
            hora_part = data.split('T')[1].split('-')[0]
            return f"{data_part[8:10]}/{data_part[5:7]}/{data_part[:4]} {hora_part}"
        return data
    except:
        return data

# ------------------------
# Ler XML NF-e
# ------------------------
def ler_nfe(xml_file):
    """Função simplificada e robusta para ler XML NF-e"""
    try:
        tree = ET.parse(xml_file)
        root = tree.getroot()

        namespaces = [
            {"nfe": "http://www.portalfiscal.inf.br/nfe"},
            {"": "http://www.portalfiscal.inf.br/nfe"},
            {}
        ]

        infNFe = None
        ns = None
        for namespace in namespaces:
            try:
                infNFe = root.find(".//nfe:infNFe", namespace) if namespace else root.find(".//infNFe")
                if infNFe is not None:
                    ns = namespace
                    break
            except Exception:
                continue

        if infNFe is None:
            raise Exception("Não foi possível encontrar infNFe no XML")

        def find_element(parent, tag):
            return parent.find(f"nfe:{tag}", ns) if ns else parent.find(tag)

        def get_text(parent, tag, default="N/A"):
            return parent.findtext(f"nfe:{tag}", default, ns) if ns else parent.findtext(tag, default)

        # Identificação
        ide = find_element(infNFe, "ide")
        numero = get_text(ide, "nNF", "N/A")
        serie = get_text(ide, "serie", "N/A")
        data_emissao = formatar_data(get_text(ide, "dhEmi", "N/A"))
        nat_op = get_text(ide, "natOp", "N/A")
        chave = infNFe.get("Id", "").replace("NFe", "")

        # Emitente
        emit = find_element(infNFe, "emit")
        end_emit = find_element(emit, "enderEmit")
        emitente = {
            "nome": get_text(emit, "xNome", "N/A"),
            "cnpj": get_text(emit, "CNPJ", "N/A"),
            "ie": get_text(emit, "IE", "N/A"),
            "endereco": f"{get_text(end_emit, 'xLgr', 'N/A')}, {get_text(end_emit, 'nro', 'N/A')}",
            "bairro": get_text(end_emit, "xBairro", "N/A"),
            "municipio": get_text(end_emit, "xMun", "N/A"),
            "uf": get_text(end_emit, "UF", "N/A"),
            "cep": get_text(end_emit, "CEP", "N/A"),
            "fone": get_text(end_emit, "fone", "N/A")
        }

        # Destinatário
        dest = find_element(infNFe, "dest")
        end_dest = find_element(dest, "enderDest")
        destinatario = {
            "nome": get_text(dest, "xNome", "N/A"),
            "cnpj": get_text(dest, "CNPJ", get_text(dest, "CPF", "N/A")),
            "ie": get_text(dest, "IE", "N/A"),
            "endereco": f"{get_text(end_dest, 'xLgr', 'N/A')}, {get_text(end_dest, 'nro', 'N/A')}",
            "bairro": get_text(end_dest, "xBairro", "N/A"),
            "municipio": get_text(end_dest, "xMun", "N/A"),
            "uf": get_text(end_dest, "UF", "N/A"),
            "cep": get_text(end_dest, "CEP", "N/A"),
            "pais": get_text(end_dest, "xPais", "N/A")
        }

        # Itens
        itens = []
        for det in (infNFe.findall("nfe:det", ns) if ns else infNFe.findall("det")):
            prod = find_element(det, "prod")
            imposto = find_element(det, "imposto")

            item = {
                "codigo": get_text(prod, "cProd", "N/A"),
                "descricao": get_text(prod, "xProd", "N/A"),
                "ncm": get_text(prod, "NCM", "N/A"),
                "cfop": get_text(prod, "CFOP", "N/A"),
                "unidade": get_text(prod, "uCom", "N/A"),
                "quantidade": get_text(prod, "qCom", "0"),
                "valor_unitario": get_text(prod, "vUnCom", "0.00"),
                "valor_total": get_text(prod, "vProd", "0.00"),
                "desconto": get_text(prod, "vDesc", "0.00"),
                "informacoes": get_text(prod, "infAdProd", ""),
                "icms_cst": "N/A",
                "icms_base": "0.00",
                "icms_aliquota": "0.00",
                "icms_valor": "0.00",
                "icms_st_base": "0.00",
                "icms_st_aliquota": "0.00",
                "icms_st_valor": "0.00",
                "ipi_cst": "N/A",
                "ipi_base": "0.00",
                "ipi_aliquota": "0.00",
                "ipi_valor": "0.00",
                "pis_cst": "N/A",
                "pis_base": "0.00",
                "pis_aliquota": "0.00",
                "pis_valor": "0.00",
                "cofins_cst": "N/A",
                "cofins_base": "0.00",
                "cofins_aliquota": "0.00",
                "cofins_valor": "0.00"
            }

            if imposto is not None:
                # ICMS
                icms = find_element(imposto, "ICMS")
                if icms is not None:
                    for icms_tag in [
                        "ICMS00", "ICMS10", "ICMS20", "ICMS30", "ICMS40",
                        "ICMS51", "ICMS60", "ICMS70", "ICMS90"
                    ]:
                        icms_tipo = find_element(icms, icms_tag)
                        if icms_tipo is not None:
                            item["icms_cst"] = get_text(icms_tipo, "CST", "N/A")
                            item["icms_base"] = get_text(icms_tipo, "vBC", "0.00")
                            item["icms_aliquota"] = get_text(icms_tipo, "pICMS", "0.00")
                            item["icms_valor"] = get_text(icms_tipo, "vICMS", "0.00")
                            item["icms_st_base"] = get_text(icms_tipo, "vBCST", "0.00")
                            item["icms_st_aliquota"] = get_text(icms_tipo, "pICMSST", "0.00")
                            item["icms_st_valor"] = get_text(icms_tipo, "vICMSST", "0.00")
                            break

                # IPI
                ipi = find_element(imposto, "IPI")
                if ipi is not None:
                    ipi_trib = find_element(ipi, "IPITrib")
                    if ipi_trib is not None:
                        item["ipi_cst"] = get_text(ipi_trib, "CST", "N/A")
                        item["ipi_base"] = get_text(ipi_trib, "vBC", "0.00")
                        item["ipi_aliquota"] = get_text(ipi_trib, "pIPI", "0.00")
                        item["ipi_valor"] = get_text(ipi_trib, "vIPI", "0.00")

                # PIS
                pis = find_element(imposto, "PIS")
                if pis is not None:
                    for pis_tag in ["PISAliq", "PISQtde", "PISNT", "PISOutr"]:
                        pis_tipo = find_element(pis, pis_tag)
                        if pis_tipo is not None:
                            item["pis_cst"] = get_text(pis_tipo, "CST", "N/A")
                            item["pis_base"] = get_text(pis_tipo, "vBC", "0.00")
                            item["pis_aliquota"] = get_text(pis_tipo, "pPIS", "0.00")
                            item["pis_valor"] = get_text(pis_tipo, "vPIS", "0.00")
                            break

                # COFINS
                cofins = find_element(imposto, "COFINS")
                if cofins is not None:
                    for cofins_tag in ["COFINSAliq", "COFINSQtde", "COFINSNT", "COFINSOutr"]:
                        cofins_tipo = find_element(cofins, cofins_tag)
                        if cofins_tipo is not None:
                            item["cofins_cst"] = get_text(cofins_tipo, "CST", "N/A")
                            item["cofins_base"] = get_text(cofins_tipo, "vBC", "0.00")
                            item["cofins_aliquota"] = get_text(cofins_tipo, "pCOFINS", "0.00")
                            item["cofins_valor"] = get_text(cofins_tipo, "vCOFINS", "0.00")
                            break

            itens.append(item)

        # Totais
        total = find_element(infNFe, "total")
        icms_tot = find_element(total, "ICMSTot")
        totais = {
            "vProd": get_text(icms_tot, "vProd", "0.00"),
            "vBC": get_text(icms_tot, "vBC", "0.00"),
            "vICMS": get_text(icms_tot, "vICMS", "0.00"),
            "vIPI": get_text(icms_tot, "vIPI", "0.00"),
            "vPIS": get_text(icms_tot, "vPIS", "0.00"),
            "vCOFINS": get_text(icms_tot, "vCOFINS", "0.00"),
            "vFrete": get_text(icms_tot, "vFrete", "0.00"),
            "vSeg": get_text(icms_tot, "vSeg", "0.00"),
            "vDesc": get_text(icms_tot, "vDesc", "0.00"),
            "vOutro": get_text(icms_tot, "vOutro", "0.00"),
            "vNF": get_text(icms_tot, "vNF", "0.00")
        }

        # Informações adicionais
        infAdic = find_element(infNFe, "infAdic")
        inf_cpl = find_element(infAdic, "infCpl") if infAdic is not None else None
        inf_text = inf_cpl.text if inf_cpl is not None else ""

        return {
            "numero": numero,
            "serie": serie,
            "data_emissao": data_emissao,
            "natureza_operacao": nat_op,
            "chave": chave,
            "emitente": emitente,
            "destinatario": destinatario,
            "itens": itens,
            "totais": totais,
            "informacoes_adicionais": inf_text
        }
    except Exception as e:
        raise Exception(f"Erro ao processar XML: {str(e)}")

# ------------------------
# DANFE Viewer
# ------------------------
class DANFEViewer(QWidget):
    def __init__(self, nota):
        super().__init__()
        self.setWindowTitle(f"DANFE - NF-e {nota['numero']}")
        self.resize(1000, 800)
        
        # Configurar janela para não fechar automaticamente
        self.setAttribute(Qt.WA_DeleteOnClose, False)
        self.setWindowModality(Qt.NonModal)
        
        # Widget principal para scroll
        main_widget = QWidget()
        main_layout = QVBoxLayout()
        main_layout.setSpacing(2)
        main_layout.setContentsMargins(5, 5, 5, 5)
        
        # Cabeçalho DANFE
        self._criar_cabecalho(main_layout, nota)
        
        # Informações da operação
        self._criar_info_operacao(main_layout, nota)
        
        # Emitente e Destinatário
        self._criar_emitente_destinatario(main_layout, nota)
        
        # Produtos
        self._criar_produtos(main_layout, nota)
        
        # Cálculo do Imposto
        self._criar_calculo_imposto(main_layout, nota)
        
        # Informações adicionais
        self._criar_info_adicionais(main_layout, nota)
        
        # Rodapé
        self._criar_rodape(main_layout, nota)
        
        main_widget.setLayout(main_layout)
        
        # Scroll area
        scroll = QScrollArea()
        scroll.setWidget(main_widget)
        scroll.setWidgetResizable(True)
        
        # Layout final
        final_layout = QVBoxLayout()
        final_layout.addWidget(scroll)
        self.setLayout(final_layout)

    def _criar_cabecalho(self, layout, nota):
        """Cria o cabeçalho DANFE"""
        # Frame principal do cabeçalho
        header_frame = QFrame()
        header_frame.setFrameStyle(QFrame.Box)
        header_frame.setLineWidth(2)
        header_layout = QHBoxLayout()
        header_layout.setSpacing(5)
        
        # Caixa de recebimento (esquerda)
        receipt_frame = QFrame()
        receipt_frame.setFrameStyle(QFrame.Box)
        receipt_frame.setStyleSheet("background-color: #f0f0f0;")
        receipt_layout = QVBoxLayout()
        receipt_layout.setSpacing(2)
        
        receipt_label = QLabel("RECEBEMOS DE")
        receipt_label.setFont(QFont("Arial", 8, QFont.Bold))
        receipt_label.setAlignment(Qt.AlignCenter)
        receipt_layout.addWidget(receipt_label)
        
        destinatario_nome = QLabel(nota['destinatario']['nome'].upper())
        destinatario_nome.setFont(QFont("Arial", 7, QFont.Bold))
        destinatario_nome.setAlignment(Qt.AlignCenter)
        destinatario_nome.setWordWrap(True)
        receipt_layout.addWidget(destinatario_nome)
        
        receipt_text = QLabel("OS PRODUTOS E/OU SERVIÇOS CONSTANTES\nDA NOTA FISCAL ELETRÔNICA INDICADA ABAIXO")
        receipt_text.setFont(QFont("Arial", 6))
        receipt_text.setAlignment(Qt.AlignCenter)
        receipt_text.setWordWrap(True)
        receipt_layout.addWidget(receipt_text)
        
        emissao_label = QLabel(f"EMISSÃO: {nota['data_emissao']}")
        emissao_label.setFont(QFont("Arial", 7, QFont.Bold))
        emissao_label.setAlignment(Qt.AlignCenter)
        receipt_layout.addWidget(emissao_label)
        
        valor_label = QLabel(f"VALOR TOTAL: {formatar_moeda(nota['totais']['vNF'])}")
        valor_label.setFont(QFont("Arial", 7, QFont.Bold))
        valor_label.setAlignment(Qt.AlignCenter)
        receipt_layout.addWidget(valor_label)
        
        destinatario_label = QLabel(f"DESTINATÁRIO: {nota['emitente']['nome'].upper()}")
        destinatario_label.setFont(QFont("Arial", 7, QFont.Bold))
        destinatario_label.setAlignment(Qt.AlignCenter)
        destinatario_label.setWordWrap(True)
        receipt_layout.addWidget(destinatario_label)
        
        receipt_frame.setLayout(receipt_layout)
        header_layout.addWidget(receipt_frame)
        
        # Caixa central - Identificação da NF-e
        nfe_frame = QFrame()
        nfe_frame.setFrameStyle(QFrame.Box)
        nfe_frame.setStyleSheet("background-color: #e0e0e0;")
        nfe_layout = QVBoxLayout()
        nfe_layout.setSpacing(2)
        
        nfe_label = QLabel("NOTA FISCAL ELETRÔNICA")
        nfe_label.setFont(QFont("Arial", 10, QFont.Bold))
        nfe_label.setAlignment(Qt.AlignCenter)
        nfe_layout.addWidget(nfe_label)
        
        numero_label = QLabel(f"Nº {nota['numero']}")
        numero_label.setFont(QFont("Arial", 12, QFont.Bold))
        numero_label.setAlignment(Qt.AlignCenter)
        nfe_layout.addWidget(numero_label)
        
        serie_label = QLabel(f"SÉRIE {nota['serie']}")
        serie_label.setFont(QFont("Arial", 8, QFont.Bold))
        serie_label.setAlignment(Qt.AlignCenter)
        nfe_layout.addWidget(serie_label)
        
        nfe_frame.setLayout(nfe_layout)
        header_layout.addWidget(nfe_frame)
        
        # Caixa direita - DANFE e código de barras
        danfe_frame = QFrame()
        danfe_frame.setFrameStyle(QFrame.Box)
        danfe_frame.setStyleSheet("background-color: #d0d0d0; padding: 10px;")
        danfe_layout = QVBoxLayout()
        danfe_layout.setSpacing(5)
        
        danfe_label = QLabel("DANFE")
        danfe_label.setFont(QFont("Arial", 12, QFont.Bold))
        danfe_label.setAlignment(Qt.AlignCenter)
        danfe_layout.addWidget(danfe_label)
        
        # Código de barras
        if nota['chave']:
            # Mostrar apenas a chave de acesso de forma simples
            chave_label = QLabel(f"CHAVE: {nota['chave']}")
            chave_label.setFont(QFont("Arial", 10, QFont.Bold))
            chave_label.setAlignment(Qt.AlignCenter)
            chave_label.setWordWrap(True)
            chave_label.setStyleSheet("color: #000; padding: 10px;")
            danfe_layout.addWidget(chave_label)
        
        danfe_frame.setLayout(danfe_layout)
        header_layout.addWidget(danfe_frame)
        
        header_frame.setLayout(header_layout)
        layout.addWidget(header_frame)

    def _criar_info_operacao(self, layout, nota):
        """Cria seção de informações da operação"""
        info_frame = QFrame()
        info_frame.setFrameStyle(QFrame.Box)
        info_layout = QHBoxLayout()
        
        # Natureza da operação
        nat_op_label = QLabel(f"NATUREZA DA OPERAÇÃO: {nota['natureza_operacao']}")
        nat_op_label.setFont(QFont("Arial", 8, QFont.Bold))
        info_layout.addWidget(nat_op_label)
        
        # IE e CNPJ
        ie_label = QLabel(f"IE: {nota['emitente']['ie']}")
        ie_label.setFont(QFont("Arial", 8))
        info_layout.addWidget(ie_label)
        
        cnpj_label = QLabel(f"CNPJ: {nota['emitente']['cnpj']}")
        cnpj_label.setFont(QFont("Arial", 8))
        info_layout.addWidget(cnpj_label)
        
        info_frame.setLayout(info_layout)
        layout.addWidget(info_frame)

    def _criar_emitente_destinatario(self, layout, nota):
        """Cria seção de emitente e destinatário"""
        # Frame principal
        main_frame = QFrame()
        main_frame.setFrameStyle(QFrame.Box)
        main_layout = QHBoxLayout()
        
        # Emitente
        emit_frame = QFrame()
        emit_frame.setFrameStyle(QFrame.Box)
        emit_layout = QVBoxLayout()
        
        emit_title = QLabel("EMITENTE")
        emit_title.setFont(QFont("Arial", 9, QFont.Bold))
        emit_title.setAlignment(Qt.AlignCenter)
        emit_layout.addWidget(emit_title)
        
        emit_nome = QLabel(nota['emitente']['nome'])
        emit_nome.setFont(QFont("Arial", 8, QFont.Bold))
        emit_nome.setWordWrap(True)
        emit_layout.addWidget(emit_nome)
        
        emit_cnpj = QLabel(f"CNPJ: {nota['emitente']['cnpj']}")
        emit_cnpj.setFont(QFont("Arial", 7))
        emit_layout.addWidget(emit_cnpj)
        
        emit_ie = QLabel(f"IE: {nota['emitente']['ie']}")
        emit_ie.setFont(QFont("Arial", 7))
        emit_layout.addWidget(emit_ie)
        
        emit_end = QLabel(f"END: {nota['emitente']['endereco']}")
        emit_end.setFont(QFont("Arial", 7))
        emit_end.setWordWrap(True)
        emit_layout.addWidget(emit_end)
        
        emit_bairro = QLabel(f"BAIRRO: {nota['emitente']['bairro']}")
        emit_bairro.setFont(QFont("Arial", 7))
        emit_layout.addWidget(emit_bairro)
        
        emit_cidade = QLabel(f"{nota['emitente']['municipio']} - {nota['emitente']['uf']}")
        emit_cidade.setFont(QFont("Arial", 7))
        emit_layout.addWidget(emit_cidade)
        
        emit_cep = QLabel(f"CEP: {nota['emitente']['cep']}")
        emit_cep.setFont(QFont("Arial", 7))
        emit_layout.addWidget(emit_cep)
        
        emit_frame.setLayout(emit_layout)
        main_layout.addWidget(emit_frame)
        
        # Destinatário
        dest_frame = QFrame()
        dest_frame.setFrameStyle(QFrame.Box)
        dest_layout = QVBoxLayout()
        
        dest_title = QLabel("DESTINATÁRIO")
        dest_title.setFont(QFont("Arial", 9, QFont.Bold))
        dest_title.setAlignment(Qt.AlignCenter)
        dest_layout.addWidget(dest_title)
        
        dest_nome = QLabel(nota['destinatario']['nome'])
        dest_nome.setFont(QFont("Arial", 8, QFont.Bold))
        dest_nome.setWordWrap(True)
        dest_layout.addWidget(dest_nome)
        
        dest_cnpj = QLabel(f"CNPJ/CPF: {nota['destinatario']['cnpj']}")
        dest_cnpj.setFont(QFont("Arial", 7))
        dest_layout.addWidget(dest_cnpj)
        
        dest_ie = QLabel(f"IE: {nota['destinatario']['ie']}")
        dest_ie.setFont(QFont("Arial", 7))
        dest_layout.addWidget(dest_ie)
        
        dest_end = QLabel(f"END: {nota['destinatario']['endereco']}")
        dest_end.setFont(QFont("Arial", 7))
        dest_end.setWordWrap(True)
        dest_layout.addWidget(dest_end)
        
        dest_bairro = QLabel(f"BAIRRO: {nota['destinatario']['bairro']}")
        dest_bairro.setFont(QFont("Arial", 7))
        dest_layout.addWidget(dest_bairro)
        
        dest_cidade = QLabel(f"{nota['destinatario']['municipio']} - {nota['destinatario']['uf']}")
        dest_cidade.setFont(QFont("Arial", 7))
        dest_layout.addWidget(dest_cidade)
        
        dest_cep = QLabel(f"CEP: {nota['destinatario']['cep']}")
        dest_cep.setFont(QFont("Arial", 7))
        dest_layout.addWidget(dest_cep)
        
        dest_frame.setLayout(dest_layout)
        main_layout.addWidget(dest_frame)
        
        main_frame.setLayout(main_layout)
        layout.addWidget(main_frame)

    def _criar_produtos(self, layout, nota):
        """Cria tabela de produtos"""
        produtos_frame = QFrame()
        produtos_frame.setFrameStyle(QFrame.Box)
        produtos_layout = QVBoxLayout()
        
        produtos_title = QLabel("PRODUTOS/SERVIÇOS")
        produtos_title.setFont(QFont("Arial", 9, QFont.Bold))
        produtos_title.setAlignment(Qt.AlignCenter)
        produtos_layout.addWidget(produtos_title)
        
        # Tabela de produtos
        table = QTableWidget()
        table.setColumnCount(15)
        table.setHorizontalHeaderLabels([
            "CÓDIGO", "DESCRIÇÃO", "NCM/SH", "O/CST", "CFOP", "UN", "QUANT", 
            "VALOR UNIT", "VALOR TOTAL", "VALOR DESC", "B.CÁLC ICMS", 
            "VALOR ICMS", "VALOR IPI", "ALIQ. ICMS", "ALIQ. IPI"
        ])
        
        # Configurar tabela
        table.setRowCount(len(nota['itens']))
        table.setAlternatingRowColors(True)
        
        # Preencher dados
        for row, item in enumerate(nota['itens']):
            table.setItem(row, 0, QTableWidgetItem(item['codigo']))
            table.setItem(row, 1, QTableWidgetItem(quebrar_linha(item['descricao'], 50)))
            table.setItem(row, 2, QTableWidgetItem(item['ncm']))
            table.setItem(row, 3, QTableWidgetItem(item['icms_cst']))
            table.setItem(row, 4, QTableWidgetItem(item['cfop']))
            table.setItem(row, 5, QTableWidgetItem(item['unidade']))
            table.setItem(row, 6, QTableWidgetItem(formatar_numero(item['quantidade'])))
            table.setItem(row, 7, QTableWidgetItem(formatar_moeda(item['valor_unitario'])))
            table.setItem(row, 8, QTableWidgetItem(formatar_moeda(item['valor_total'])))
            table.setItem(row, 9, QTableWidgetItem(formatar_moeda(item['desconto'])))
            table.setItem(row, 10, QTableWidgetItem(formatar_moeda(item['icms_base'])))
            table.setItem(row, 11, QTableWidgetItem(formatar_moeda(item['icms_valor'])))
            table.setItem(row, 12, QTableWidgetItem(formatar_moeda(item['ipi_valor'])))
            table.setItem(row, 13, QTableWidgetItem(f"{item['icms_aliquota']}%"))
            table.setItem(row, 14, QTableWidgetItem(f"{item['ipi_aliquota']}%"))
        
        # Ajustar larguras das colunas
        table.resizeColumnsToContents()
        produtos_layout.addWidget(table)
        
        produtos_frame.setLayout(produtos_layout)
        layout.addWidget(produtos_frame)

    def _criar_calculo_imposto(self, layout, nota):
        """Cria seção de cálculo do imposto"""
        calc_frame = QFrame()
        calc_frame.setFrameStyle(QFrame.Box)
        calc_layout = QVBoxLayout()
        
        calc_title = QLabel("CÁLCULO DO IMPOSTO")
        calc_title.setFont(QFont("Arial", 9, QFont.Bold))
        calc_title.setAlignment(Qt.AlignCenter)
        calc_layout.addWidget(calc_title)
        
        # Grid de campos
        grid_layout = QHBoxLayout()
        
        # Coluna esquerda
        left_frame = QFrame()
        left_frame.setFrameStyle(QFrame.Box)
        left_layout = QVBoxLayout()
        
        campos_esquerda = [
            ("BASE DE CÁLCULO DO ICMS", formatar_moeda(nota['totais']['vBC'])),
            ("VALOR TOTAL DO ICMS", formatar_moeda(nota['totais']['vICMS'])),
            ("BASE DE CÁLCULO DO ICMS ST", formatar_moeda(nota['totais'].get('vBCST', '0.00'))),
            ("VALOR TOTAL DO ICMS ST", formatar_moeda(nota['totais'].get('vICMSST', '0.00'))),
            ("VALOR TOTAL DOS PRODUTOS", formatar_moeda(nota['totais']['vProd'])),
            ("VALOR DO FRETE", formatar_moeda(nota['totais']['vFrete'])),
            ("VALOR DO SEGURO", formatar_moeda(nota['totais']['vSeg'])),
            ("OUTRAS DESPESAS ACESSÓRIAS", formatar_moeda(nota['totais']['vOutro'])),
            ("VALOR TOTAL DO IPI", formatar_moeda(nota['totais']['vIPI']))
        ]
        
        for label_text, value_text in campos_esquerda:
            field_layout = QHBoxLayout()
            label = QLabel(label_text)
            label.setFont(QFont("Arial", 7))
            label.setMinimumWidth(200)
            field_layout.addWidget(label)
            
            value = QLabel(value_text)
            value.setFont(QFont("Arial", 7, QFont.Bold))
            value.setAlignment(Qt.AlignRight)
            field_layout.addWidget(value)
            
            left_layout.addLayout(field_layout)
        
        left_frame.setLayout(left_layout)
        grid_layout.addWidget(left_frame)
        
        # Coluna direita
        right_frame = QFrame()
        right_frame.setFrameStyle(QFrame.Box)
        right_layout = QVBoxLayout()
        
        campos_direita = [
            ("VALOR TOTAL DO PIS", formatar_moeda(nota['totais']['vPIS'])),
            ("VALOR TOTAL DO COFINS", formatar_moeda(nota['totais']['vCOFINS'])),
            ("VALOR TOTAL DA NOTA", formatar_moeda(nota['totais']['vNF'])),
            ("VALOR DO DESCONTO", formatar_moeda(nota['totais']['vDesc']))
        ]
        
        for label_text, value_text in campos_direita:
            field_layout = QHBoxLayout()
            label = QLabel(label_text)
            label.setFont(QFont("Arial", 7))
            label.setMinimumWidth(200)
            field_layout.addWidget(label)
            
            value = QLabel(value_text)
            value.setFont(QFont("Arial", 7, QFont.Bold))
            value.setAlignment(Qt.AlignRight)
            field_layout.addWidget(value)
            
            right_layout.addLayout(field_layout)
        
        right_frame.setLayout(right_layout)
        grid_layout.addWidget(right_frame)
        
        calc_layout.addLayout(grid_layout)
        calc_frame.setLayout(calc_layout)
        layout.addWidget(calc_frame)

    def _criar_info_adicionais(self, layout, nota):
        """Cria seção de informações adicionais"""
        info_frame = QFrame()
        info_frame.setFrameStyle(QFrame.Box)
        info_layout = QVBoxLayout()
        
        info_title = QLabel("INFORMAÇÕES ADICIONAIS")
        info_title.setFont(QFont("Arial", 9, QFont.Bold))
        info_title.setAlignment(Qt.AlignCenter)
        info_layout.addWidget(info_title)
        
        # Transportadora
        transp_label = QLabel("TRANSPORTADORA: N/A")
        transp_label.setFont(QFont("Arial", 7))
        transp_label.setWordWrap(True)
        info_layout.addWidget(transp_label)
        
        # Dados adicionais
        if nota['informacoes_adicionais']:
            dados_label = QLabel(f"DADOS ADICIONAIS: {nota['informacoes_adicionais']}")
            dados_label.setFont(QFont("Arial", 7))
            dados_label.setWordWrap(True)
        info_layout.addWidget(dados_label)
        
        info_frame.setLayout(info_layout)
        layout.addWidget(info_frame)

    def _criar_rodape(self, layout, nota):
        """Cria rodapé com chave de acesso e protocolo"""
        rodape_frame = QFrame()
        rodape_frame.setFrameStyle(QFrame.Box)
        rodape_layout = QVBoxLayout()
        
        # Chave de acesso
        chave_label = QLabel(f"CHAVE DE ACESSO: {nota['chave']}")
        chave_label.setFont(QFont("Arial", 8, QFont.Bold))
        chave_label.setAlignment(Qt.AlignCenter)
        rodape_layout.addWidget(chave_label)
        
        # Protocolo
        protocolo_label = QLabel("PROTOCOLO: N/A")
        protocolo_label.setFont(QFont("Arial", 7))
        protocolo_label.setAlignment(Qt.AlignCenter)
        rodape_layout.addWidget(protocolo_label)
        
        # Links SEFAZ
        links_label = QLabel("CONSULTA: www.nfe.fazenda.gov.br/portal/consultaRecaptcha.aspx")
        links_label.setFont(QFont("Arial", 6))
        links_label.setAlignment(Qt.AlignCenter)
        rodape_layout.addWidget(links_label)
        
        rodape_frame.setLayout(rodape_layout)
        layout.addWidget(rodape_frame)

# ------------------------
# Execução de teste
# ------------------------
if __name__ == "__main__":
    try:
        xml_file = "nota_exemplo.xml"
        nota = ler_nfe(xml_file)

        app = QApplication(sys.argv)
        viewer = DANFEViewer(nota)
        viewer.show()
        sys.exit(app.exec())
    except Exception as e:
        print(f"Erro: {e}")