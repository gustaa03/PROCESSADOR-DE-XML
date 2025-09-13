"""
Módulo de Processamento de Dados
Combina dados de produtos e impostos em formato tabular
"""

from typing import Dict, List, Any
import pandas as pd
import logging

logger = logging.getLogger(__name__)

class DataProcessor:
    """Processa e combina dados de XMLs em formato tabular"""
    
    def __init__(self):
        self.processed_data = []
        self.selected_fields = {
            'cabecalho': [],
            'produtos': [],
            'impostos': []
        }
    
    def set_selected_fields(self, fields: Dict[str, List[str]]):
        """Define os campos selecionados para processamento"""
        self.selected_fields = fields
    
    def process_xml_data(self, xml_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Processa dados de um XML e retorna lista de linhas"""
        rows = []
        
        cabecalho = xml_data.get('cabecalho', {})
        produtos = xml_data.get('produtos', [])
        impostos = xml_data.get('impostos', [])
        
        # Para cada produto/imposto, cria uma linha
        for i, produto in enumerate(produtos):
            row = {
                'Número NF': cabecalho.get('numero', ''),
                'Item': str(i + 1)
            }
            
            # Adiciona campos do cabeçalho selecionados (exceto numero que já está fixo)
            for field in self.selected_fields.get('cabecalho', []):
                if field == 'numero':  # Pula o número da NF pois já está fixo
                    continue
                # Mapeia nomes dos campos para nomes das colunas
                elif field == 'serie':
                    row['Série'] = cabecalho.get(field, '')
                elif field == 'data_emissao':
                    row['Data de Emissão'] = cabecalho.get(field, '')
                elif field == 'cnpj_emitente':
                    row['CNPJ Emitente'] = cabecalho.get(field, '')
                elif field == 'nome_emitente':
                    row['Nome Emitente'] = cabecalho.get(field, '')
                else:
                    row[field] = cabecalho.get(field, '')
            
            # Adiciona campos do produto selecionados
            for field in self.selected_fields.get('produtos', []):
                # Mapeia nomes dos campos para nomes das colunas
                if field == 'codigo':
                    row['Código do Produto'] = produto.get(field, '')
                elif field == 'descricao':
                    row['Descrição do Produto'] = produto.get(field, '')
                elif field == 'ncm':
                    row['NCM'] = produto.get(field, '')
                elif field == 'cfop':
                    row['CFOP'] = produto.get(field, '')
                elif field == 'unidade':
                    row['Unidade'] = produto.get(field, '')
                elif field == 'quantidade':
                    row['Quantidade'] = produto.get(field, '')
                elif field == 'valor_unitario':
                    row['Valor Unitário'] = produto.get(field, '')
                elif field == 'valor_total':
                    row['Valor Total'] = produto.get(field, '')
                else:
                    row[field] = produto.get(field, '')
            
            # Adiciona campos de impostos selecionados
            if i < len(impostos):
                imposto = impostos[i]
                for field in self.selected_fields.get('impostos', []):
                    # Mapeia nomes dos campos para nomes das colunas
                    if field == 'icms_cst':
                        row['CST ICMS'] = imposto.get(field, '')
                    elif field == 'icms_base':
                        row['Base ICMS'] = imposto.get(field, '')
                    elif field == 'icms_base_st':
                        row['Base ICMS ST'] = imposto.get(field, '')
                    elif field == 'icms_aliquota':
                        row['Alíquota ICMS (%)'] = imposto.get(field, '')
                    elif field == 'icms_valor':
                        row['Valor ICMS'] = imposto.get(field, '')
                    elif field == 'icms_st':
                        row['Valor ICMS ST'] = imposto.get(field, '')
                    elif field == 'ipi_aliquota':
                        row['Alíquota IPI (%)'] = imposto.get(field, '')
                    elif field == 'ipi_valor':
                        row['Valor IPI'] = imposto.get(field, '')
                    elif field == 'pis_base':
                        row['Base PIS'] = imposto.get(field, '')
                    elif field == 'pis_aliquota':
                        row['Alíquota PIS (%)'] = imposto.get(field, '')
                    elif field == 'pis_valor':
                        row['Valor PIS'] = imposto.get(field, '')
                    elif field == 'cofins_base':
                        row['Base COFINS'] = imposto.get(field, '')
                    elif field == 'cofins_aliquota':
                        row['Alíquota COFINS (%)'] = imposto.get(field, '')
                    elif field == 'cofins_valor':
                        row['Valor COFINS'] = imposto.get(field, '')
                    else:
                        row[field] = imposto.get(field, '')
            else:
                # Se não há imposto correspondente, preenche com vazio
                for field in self.selected_fields.get('impostos', []):
                    # Mapeia nomes dos campos para nomes das colunas
                    if field == 'icms_cst':
                        row['CST ICMS'] = ''
                    elif field == 'icms_base':
                        row['Base ICMS'] = ''
                    elif field == 'icms_aliquota':
                        row['Alíquota ICMS (%)'] = ''
                    elif field == 'icms_valor':
                        row['Valor ICMS'] = ''
                    elif field == 'icms_st':
                        row['Valor ICMS ST'] = ''
                    elif field == 'ipi_aliquota':
                        row['Alíquota IPI (%)'] = ''
                    elif field == 'ipi_valor':
                        row['Valor IPI'] = ''
                    elif field == 'pis_aliquota':
                        row['Alíquota PIS (%)'] = ''
                    elif field == 'pis_valor':
                        row['Valor PIS'] = ''
                    elif field == 'cofins_aliquota':
                        row['Alíquota COFINS (%)'] = ''
                    elif field == 'cofins_valor':
                        row['Valor COFINS'] = ''
                    else:
                        row[field] = ''
            
            rows.append(row)
        
        return rows
    
    def process_multiple_xmls(self, xml_data_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Processa múltiplos XMLs e retorna dados combinados"""
        all_rows = []
        
        for xml_data in xml_data_list:
            rows = self.process_xml_data(xml_data)
            all_rows.extend(rows)
        
        self.processed_data = all_rows
        return all_rows
    
    def get_dataframe(self) -> pd.DataFrame:
        """Retorna dados como DataFrame pandas"""
        if not self.processed_data:
            return pd.DataFrame()
        
        return pd.DataFrame(self.processed_data)
    
    def calculate_totals(self) -> Dict[str, float]:
        """Calcula totais dos valores monetários"""
        totals = {
            'valor_total_produtos': 0.0,
            'valor_total_icms': 0.0,
            'valor_total_icms_st': 0.0,
            'valor_total_ipi': 0.0,
            'valor_total_pis': 0.0,
            'valor_total_cofins': 0.0
        }
        
        for row in self.processed_data:
            # Soma valores de produtos
            try:
                valor_total = float(row.get('valor_total', 0))
                totals['valor_total_produtos'] += valor_total
            except (ValueError, TypeError):
                pass
            
            # Soma valores de impostos
            try:
                valor_icms = float(row.get('icms_valor', 0))
                totals['valor_total_icms'] += valor_icms
            except (ValueError, TypeError):
                pass
            
            try:
                valor_icms_st = float(row.get('icms_st', 0))
                totals['valor_total_icms_st'] += valor_icms_st
            except (ValueError, TypeError):
                pass
            
            try:
                valor_ipi = float(row.get('ipi_valor', 0))
                totals['valor_total_ipi'] += valor_ipi
            except (ValueError, TypeError):
                pass
            
            try:
                valor_pis = float(row.get('pis_valor', 0))
                totals['valor_total_pis'] += valor_pis
            except (ValueError, TypeError):
                pass
            
            try:
                valor_cofins = float(row.get('cofins_valor', 0))
                totals['valor_total_cofins'] += valor_cofins
            except (ValueError, TypeError):
                pass
        
        return totals
    
    def get_summary_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas resumidas dos dados"""
        if not self.processed_data:
            return {}
        
        df = self.get_dataframe()
        
        stats = {
            'total_items': len(self.processed_data),
            'total_notas': len(df['numero_nf'].unique()) if 'numero_nf' in df.columns else 0,
            'unique_products': len(df['codigo'].unique()) if 'codigo' in df.columns else 0,
            'unique_ncm': len(df['ncm'].unique()) if 'ncm' in df.columns else 0,
            'unique_cfop': len(df['cfop'].unique()) if 'cfop' in df.columns else 0
        }
        
        # Adiciona totais
        totals = self.calculate_totals()
        stats.update(totals)
        
        return stats
    
    def filter_data(self, filters: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Filtra dados baseado em critérios"""
        filtered_data = self.processed_data.copy()
        
        for field, value in filters.items():
            if field in ['numero_nf', 'codigo', 'ncm', 'cfop', 'icms_cst']:
                # Filtro exato
                filtered_data = [
                    row for row in filtered_data 
                    if str(row.get(field, '')).lower() == str(value).lower()
                ]
            elif field in ['descricao']:
                # Filtro contém
                filtered_data = [
                    row for row in filtered_data 
                    if str(value).lower() in str(row.get(field, '')).lower()
                ]
            elif field in ['valor_total', 'icms_valor', 'icms_st', 'ipi_valor']:
                # Filtro numérico
                try:
                    min_val = float(value.get('min', 0))
                    max_val = float(value.get('max', float('inf')))
                    filtered_data = [
                        row for row in filtered_data 
                        if min_val <= float(row.get(field, 0)) <= max_val
                    ]
                except (ValueError, TypeError):
                    pass
        
        return filtered_data
