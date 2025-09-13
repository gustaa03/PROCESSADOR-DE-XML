"""
Módulo de Parsing XML - NFe/CTe
Foco em campos importantes com nomenclatura simplificada
"""

import xml.etree.ElementTree as ET
from typing import Dict, List, Any, Optional
import logging
from datetime import datetime

# Configuração de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class XMLParser:
    """Parser otimizado para XMLs de NFe/CTe com campos importantes"""
    
    def __init__(self):
        # Campos importantes mapeados para nomes simples
        self.field_mappings = {
            # Cabeçalho
            'nNF': 'numero',
            'serie': 'serie', 
            'dhEmi': 'data_emissao',
            'CNPJ': 'cnpj_emitente',
            'xNome': 'nome_emitente',
            
            # Produtos
            'cProd': 'codigo_produto',
            'xProd': 'descricao_produto',
            'NCM': 'ncm',
            'CFOP': 'cfop',
            'uCom': 'unidade',
            'qCom': 'quantidade',
            'vUnCom': 'valor_unitario',
            'vProd': 'valor_total',
            
            # Impostos importantes
            'CST': 'cst',
            'vBC': 'base_calculo',
            'pICMS': 'aliquota_icms',
            'vICMS': 'valor_icms',
            'vICMSST': 'valor_icms_st',
            'pIPI': 'aliquota_ipi',
            'vIPI': 'valor_ipi',
            'pPIS': 'aliquota_pis',
            'vPIS': 'valor_pis',
            'pCOFINS': 'aliquota_cofins',
            'vCOFINS': 'valor_cofins'
        }
    
    def parse_xml(self, file_path: str) -> Dict[str, Any]:
        """Parse principal do XML"""
        try:
            tree = ET.parse(file_path)
            root = tree.getroot()
            
            # Remove namespaces
            self._remove_namespaces(root)
            
            # Extrai dados principais
            data = {
                'cabecalho': self._extract_header(root),
                'produtos': self._extract_products(root),
                'impostos': self._extract_taxes(root),
                'emitente': self._extract_emitente(root),
                'destinatario': self._extract_destinatario(root),
                'totais': self._extract_totals(root),
                'suplemento': self._extract_suplemento(root)
            }
            
            logger.info(f"XML processado com sucesso: {file_path}")
            return data
            
        except Exception as e:
            logger.error(f"Erro ao processar XML {file_path}: {str(e)}")
            raise
    
    def _remove_namespaces(self, root: ET.Element):
        """Remove namespaces XML para facilitar parsing"""
        for elem in root.iter():
            if elem.tag.startswith('{'):
                elem.tag = elem.tag.split('}', 1)[1]
    
    def _extract_header(self, root: ET.Element) -> Dict[str, str]:
        """Extrai dados do cabeçalho da nota"""
        header = {}
        
        # Identificação da nota
        ide = root.find('.//ide')
        if ide is not None:
            header['numero'] = self._get_text(ide, 'nNF')
            header['serie'] = self._get_text(ide, 'serie')
            header['natureza_operacao'] = self._get_text(ide, 'natOp')
            raw_date = self._get_text(ide, 'dhEmi')
            header['data_emissao'] = self._format_date(raw_date)
            try:
                header['hora_emissao'] = raw_date.split('T')[1][:8] if 'T' in raw_date else ''
            except Exception:
                header['hora_emissao'] = ''
        
        # Emitente
        emit = root.find('.//emit')
        if emit is not None:
            header['cnpj_emitente'] = self._get_text(emit, 'CNPJ')
            header['nome_emitente'] = self._get_text(emit, 'xNome')
        
        return header

    def _extract_emitente(self, root: ET.Element) -> Dict[str, str]:
        emit_data: Dict[str, str] = {}
        emit = root.find('.//emit')
        if emit is not None:
            emit_data['nome'] = self._get_text(emit, 'xNome')
            emit_data['cnpj'] = self._get_text(emit, 'CNPJ')
            emit_data['ie'] = self._get_text(emit, 'IE')
            end = emit.find('enderEmit')
            if end is not None:
                emit_data['endereco'] = self._compose_address(end)
        return emit_data

    def _extract_destinatario(self, root: ET.Element) -> Dict[str, str]:
        dest_data: Dict[str, str] = {}
        dest = root.find('.//dest')
        if dest is not None:
            dest_data['nome'] = self._get_text(dest, 'xNome')
            dest_data['cnpj'] = self._get_text(dest, 'CNPJ') or self._get_text(dest, 'CPF')
            dest_data['ie'] = self._get_text(dest, 'IE')
            end = dest.find('enderDest')
            if end is not None:
                dest_data['endereco'] = self._compose_address(end)
        return dest_data

    def _extract_totals(self, root: ET.Element) -> Dict[str, str]:
        totals: Dict[str, str] = {}
        icmstot = root.find('.//total/ICMSTot')
        if icmstot is not None:
            totals['vProd'] = self._get_text(icmstot, 'vProd')
            totals['vBC'] = self._get_text(icmstot, 'vBC')
            totals['vICMS'] = self._get_text(icmstot, 'vICMS')
            totals['vICMSST'] = self._get_text(icmstot, 'vICMSST')
            totals['vBCST'] = self._get_text(icmstot, 'vBCST')
            totals['vICMSUFRemet'] = self._get_text(icmstot, 'vICMSUFRemet')
            totals['vFCPUFDest'] = self._get_text(icmstot, 'vFCPUFDest')
            totals['vICMSUFDest'] = self._get_text(icmstot, 'vICMSUFDest')
            totals['vII'] = self._get_text(icmstot, 'vII')
            totals['vTotTrib'] = self._get_text(icmstot, 'vTotTrib')
            totals['vIPI'] = self._get_text(icmstot, 'vIPI')
            totals['vPIS'] = self._get_text(icmstot, 'vPIS')
            totals['vCOFINS'] = self._get_text(icmstot, 'vCOFINS')
            totals['vNF'] = self._get_text(icmstot, 'vNF')
            totals['vFrete'] = self._get_text(icmstot, 'vFrete')
            totals['vSeg'] = self._get_text(icmstot, 'vSeg')
            totals['vDesc'] = self._get_text(icmstot, 'vDesc')
            totals['vOutro'] = self._get_text(icmstot, 'vOutro')
        transp = root.find('.//transp')
        if transp is not None:
            transporta = transp.find('transporta')
            totals['transportadora'] = self._get_text(transporta, 'xNome') if transporta is not None else ''
        return totals

    def _extract_suplemento(self, root: ET.Element) -> Dict[str, str]:
        supl: Dict[str, str] = {}
        inf = root.find('.//infNFe')
        if inf is not None:
            inf_id = inf.get('Id', '')
            if inf_id.startswith('NFe'):
                supl['chave_acesso'] = inf_id[3:]
        qrcode = root.find('.//infNFeSupl/qrCode')
        if qrcode is not None and qrcode.text:
            supl['qr_code'] = qrcode.text
        return supl

    def _compose_address(self, end_elem: ET.Element) -> str:
        rua = self._get_text(end_elem, 'xLgr')
        nro = self._get_text(end_elem, 'nro')
        bairro = self._get_text(end_elem, 'xBairro')
        cidade = self._get_text(end_elem, 'xMun')
        uf = self._get_text(end_elem, 'UF')
        cep = self._get_text(end_elem, 'CEP')
        address = ''
        if rua:
            address += rua
        if nro:
            address += f", {nro}"
        mid = ' – '.join([p for p in [bairro, f"{cidade}/{uf}" if (cidade or uf) else ''] if p])
        if mid:
            address += f" – {mid}"
        if cep:
            address += f" – CEP: {cep}"
        return address
    
    def _extract_products(self, root: ET.Element) -> List[Dict[str, str]]:
        """Extrai dados dos produtos"""
        products = []
        
        dets = root.findall('.//det')
        for det in dets:
            prod = det.find('prod')
            if prod is not None:
                product = {
                    'codigo': self._get_text(prod, 'cProd'),
                    'descricao': self._get_text(prod, 'xProd'),
                    'ncm': self._get_text(prod, 'NCM'),
                    'cfop': self._get_text(prod, 'CFOP'),
                    'unidade': self._get_text(prod, 'uCom'),
                    'quantidade': self._get_text(prod, 'qCom'),
                    'valor_unitario': self._get_text(prod, 'vUnCom'),
                    'valor_total': self._get_text(prod, 'vProd'),
                    'desconto': self._get_text(prod, 'vDesc')
                }
                products.append(product)
        
        return products
    
    def _extract_taxes(self, root: ET.Element) -> List[Dict[str, str]]:
        """Extrai impostos detalhados por produto"""
        taxes = []
        
        dets = root.findall('.//det')
        for i, det in enumerate(dets, 1):
            imposto = det.find('imposto')
            if imposto is not None:
                tax_data = {
                    'item': str(i),
                    'icms_cst': '',
                    'icms_base': '',
                    'icms_aliquota': '',
                    'icms_valor': '',
                    'icms_st': '',
                    'icms_base_st': '',
                    'icms_aliquota_st': '',
                    'ipi_aliquota': '',
                    'ipi_valor': '',
                    'pis_aliquota': '',
                    'pis_valor': '',
                    'cofins_aliquota': '',
                    'cofins_valor': ''
                }
                
                # ICMS
                icms = imposto.find('.//ICMS')
                if icms is not None:
                    for icms_type in icms:
                        tax_data['icms_cst'] = self._get_text(icms_type, 'CST')
                        tax_data['icms_base'] = self._get_text(icms_type, 'vBC')
                        # Base de cálculo do ICMS ST (vBCST)
                        if not tax_data.get('icms_base_st'):
                            tax_data['icms_base_st'] = self._get_text(icms_type, 'vBCST')
                        tax_data['icms_aliquota'] = self._get_text(icms_type, 'pICMS')
                        tax_data['icms_aliquota_st'] = self._get_text(icms_type, 'pICMSST')
                        tax_data['icms_valor'] = self._get_text(icms_type, 'vICMS')
                        tax_data['icms_st'] = self._get_text(icms_type, 'vICMSST')
                
                # IPI
                ipi = imposto.find('.//IPI')
                if ipi is not None:
                    for ipi_elem in ipi.iter():
                        if ipi_elem.tag == 'pIPI':
                            tax_data['ipi_aliquota'] = ipi_elem.text
                        elif ipi_elem.tag == 'vIPI':
                            tax_data['ipi_valor'] = ipi_elem.text
                
                # PIS (considera variantes como PISAliq, PISOutr etc.)
                pis = imposto.find('.//PIS')
                if pis is not None:
                    ppis_elem = pis.find('.//pPIS')
                    vpis_elem = pis.find('.//vPIS')
                    vbc_pis = pis.find('.//vBC')
                    tax_data['pis_aliquota'] = ppis_elem.text if ppis_elem is not None else ''
                    tax_data['pis_valor'] = vpis_elem.text if vpis_elem is not None else ''
                    tax_data['pis_base'] = vbc_pis.text if vbc_pis is not None else ''
                
                # COFINS (considera variantes como COFINSAliq, COFINSOutr etc.)
                cofins = imposto.find('.//COFINS')
                if cofins is not None:
                    pcof_elem = cofins.find('.//pCOFINS')
                    vcof_elem = cofins.find('.//vCOFINS')
                    vbc_cof = cofins.find('.//vBC')
                    tax_data['cofins_aliquota'] = pcof_elem.text if pcof_elem is not None else ''
                    tax_data['cofins_valor'] = vcof_elem.text if vcof_elem is not None else ''
                    tax_data['cofins_base'] = vbc_cof.text if vbc_cof is not None else ''
                
                taxes.append(tax_data)
        
        return taxes
    
    def _get_text(self, element: ET.Element, tag: str) -> str:
        """Extrai texto de um elemento de forma segura"""
        found = element.find(tag)
        return found.text if found is not None else ''
    
    def _format_date(self, date_str: str) -> str:
        """Formata datas ISO (YYYY-MM-DDTHH:MM:SS±TZ) para DD/MM/YYYY."""
        if not date_str:
            return ''
        try:
            dt = datetime.fromisoformat(date_str)
            return dt.strftime('%d/%m/%Y')
        except Exception:
            # Tenta cortar somente a parte da data
            try:
                return date_str[:10].split('-')[2] + '/' + date_str[:10].split('-')[1] + '/' + date_str[:10].split('-')[0]
            except Exception:
                return date_str
    
    def get_available_fields(self) -> Dict[str, List[str]]:
        """Retorna campos disponíveis organizados por categoria"""
        return {
            'cabecalho': [
                'serie', 'data_emissao', 'cnpj_emitente', 'nome_emitente'
            ],
            'produtos': [
                'codigo', 'descricao', 'ncm', 'cfop', 'unidade', 
                'quantidade', 'valor_unitario', 'valor_total'
            ],
            'impostos': [
                'icms_cst', 'icms_base', 'icms_base_st', 'icms_aliquota', 'icms_valor', 'icms_st',
                'ipi_aliquota', 'ipi_valor', 'pis_base', 'pis_aliquota', 'pis_valor',
                'cofins_base', 'cofins_aliquota', 'cofins_valor'
            ]
        }
