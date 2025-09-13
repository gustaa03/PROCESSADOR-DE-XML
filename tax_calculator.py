#!/usr/bin/env python3
"""
Calculadora de Impostos Avançada
Módulo para cálculos de impostos, ST por item e quantidade
"""

import logging
from decimal import Decimal, ROUND_HALF_UP
from typing import Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

class TaxCalculator:
    """Calculadora avançada de impostos para NFe/CTe"""
    
    def __init__(self):
        # Alíquotas padrão (podem ser configuradas)
        self.aliquotas = {
            'ICMS': {
                'SP': Decimal('18.00'),
                'RJ': Decimal('20.00'),
                'MG': Decimal('18.00'),
                'RS': Decimal('18.00'),
                'PR': Decimal('18.00'),
                'SC': Decimal('17.00'),
                'GO': Decimal('17.00'),
                'BA': Decimal('18.00'),
                'PE': Decimal('18.00'),
                'CE': Decimal('18.00'),
                'DF': Decimal('18.00'),
                'default': Decimal('18.00')
            },
            'IPI': Decimal('0.00'),  # Geralmente 0% para produtos não industrializados
            'PIS': Decimal('1.65'),
            'COFINS': Decimal('7.60'),
            'ST': {
                'SP': Decimal('18.00'),
                'RJ': Decimal('20.00'),
                'MG': Decimal('18.00'),
                'RS': Decimal('18.00'),
                'PR': Decimal('18.00'),
                'SC': Decimal('17.00'),
                'GO': Decimal('17.00'),
                'BA': Decimal('18.00'),
                'PE': Decimal('18.00'),
                'CE': Decimal('18.00'),
                'DF': Decimal('18.00'),
                'default': Decimal('18.00')
            }
        }
    
    def calcular_impostos_item(self, item: Dict) -> Dict:
        """
        Calcula todos os impostos de um item individual
        
        Args:
            item: Dicionário com dados do item
            
        Returns:
            Dicionário com todos os cálculos de impostos
        """
        try:
            # Dados básicos do item
            valor_unitario = Decimal(str(item.get('valor_unitario', 0)))
            quantidade = Decimal(str(item.get('quantidade', 1)))
            valor_total = valor_unitario * quantidade
            
            # UF de origem e destino
            uf_origem = item.get('uf_origem', 'SP')
            uf_destino = item.get('uf_destino', 'SP')
            
            # Cálculos básicos
            icms_base = valor_total
            icms_aliquota = self.aliquotas['ICMS'].get(uf_destino, self.aliquotas['ICMS']['default'])
            icms_valor = (icms_base * icms_aliquota) / Decimal('100')
            
            # IPI
            ipi_base = valor_total
            ipi_aliquota = Decimal(str(item.get('ipi_aliquota', 0)))
            ipi_valor = (ipi_base * ipi_aliquota) / Decimal('100')
            
            # PIS e COFINS
            pis_base = valor_total
            pis_valor = (pis_base * self.aliquotas['PIS']) / Decimal('100')
            
            cofins_base = valor_total
            cofins_valor = (cofins_base * self.aliquotas['COFINS']) / Decimal('100')
            
            # ST - Substituição Tributária
            st_calculo = self.calcular_st_item(item)
            
            return {
                'item_id': item.get('numero_item', ''),
                'descricao': item.get('descricao', ''),
                'quantidade': quantidade,
                'valor_unitario': valor_unitario,
                'valor_total': valor_total,
                'icms': {
                    'base': icms_base,
                    'aliquota': icms_aliquota,
                    'valor': icms_valor
                },
                'ipi': {
                    'base': ipi_base,
                    'aliquota': ipi_aliquota,
                    'valor': ipi_valor
                },
                'pis': {
                    'base': pis_base,
                    'aliquota': self.aliquotas['PIS'],
                    'valor': pis_valor
                },
                'cofins': {
                    'base': cofins_base,
                    'aliquota': self.aliquotas['COFINS'],
                    'valor': cofins_valor
                },
                'st': st_calculo,
                'total_impostos': icms_valor + ipi_valor + pis_valor + cofins_valor + st_calculo['valor']
            }
            
        except Exception as e:
            logger.error(f"Erro ao calcular impostos do item: {e}")
            return {}
    
    def calcular_st_item(self, item: Dict) -> Dict:
        """
        Calcula ST específico por item e quantidade
        
        Args:
            item: Dicionário com dados do item
            
        Returns:
            Dicionário com cálculo de ST
        """
        try:
            valor_unitario = Decimal(str(item.get('valor_unitario', 0)))
            quantidade = Decimal(str(item.get('quantidade', 1)))
            valor_total = valor_unitario * quantidade
            
            # Verificar se há ST na nota
            st_aliquota = Decimal(str(item.get('st_aliquota', 0)))
            st_base = Decimal(str(item.get('st_base', 0)))
            
            # Se não há ST específico, calcular baseado na alíquota padrão
            if st_aliquota == 0:
                uf_destino = item.get('uf_destino', 'SP')
                st_aliquota = self.aliquotas['ST'].get(uf_destino, self.aliquotas['ST']['default'])
                st_base = valor_total
            
            # Cálculo do ST
            st_valor = (st_base * st_aliquota) / Decimal('100')
            
            # Ajustes por quantidade (se aplicável)
            quantidade_ajuste = self.calcular_ajuste_quantidade(quantidade, item)
            st_valor_final = st_valor + quantidade_ajuste
            
            return {
                'base': st_base,
                'aliquota': st_aliquota,
                'valor': st_valor_final,
                'ajuste_quantidade': quantidade_ajuste,
                'quantidade': quantidade
            }
            
        except Exception as e:
            logger.error(f"Erro ao calcular ST do item: {e}")
            return {'base': 0, 'aliquota': 0, 'valor': 0, 'ajuste_quantidade': 0, 'quantidade': 0}
    
    def calcular_ajuste_quantidade(self, quantidade: Decimal, item: Dict) -> Decimal:
        """
        Calcula ajustes de ST baseados na quantidade
        
        Args:
            quantidade: Quantidade do item
            item: Dados do item
            
        Returns:
            Valor do ajuste
        """
        try:
            # Regras de ajuste por quantidade (exemplo)
            codigo_produto = item.get('codigo_produto', '')
            
            # Ajustes específicos por tipo de produto
            if codigo_produto.startswith('10'):  # Produtos alimentícios
                if quantidade > Decimal('100'):
                    return Decimal('5.00')  # Ajuste de R$ 5,00 para grandes quantidades
                elif quantidade > Decimal('50'):
                    return Decimal('2.50')
            
            elif codigo_produto.startswith('20'):  # Produtos eletrônicos
                if quantidade > Decimal('10'):
                    return Decimal('10.00')
                elif quantidade > Decimal('5'):
                    return Decimal('5.00')
            
            elif codigo_produto.startswith('30'):  # Produtos químicos
                if quantidade > Decimal('20'):
                    return Decimal('15.00')
                elif quantidade > Decimal('10'):
                    return Decimal('7.50')
            
            # Ajuste padrão baseado na quantidade
            if quantidade > Decimal('1000'):
                return Decimal('20.00')
            elif quantidade > Decimal('500'):
                return Decimal('10.00')
            elif quantidade > Decimal('100'):
                return Decimal('5.00')
            
            return Decimal('0.00')
            
        except Exception as e:
            logger.error(f"Erro ao calcular ajuste por quantidade: {e}")
            return Decimal('0.00')
    
    def calcular_impostos_nota(self, nota: Dict) -> Dict:
        """
        Calcula impostos de toda a nota
        
        Args:
            nota: Dicionário com dados da nota
            
        Returns:
            Dicionário com resumo de impostos
        """
        try:
            # Verificar se é estrutura do XML parser (produtos/impostos) ou estrutura de itens
            if 'produtos' in nota and 'impostos' in nota:
                # Estrutura do XML parser
                produtos = nota.get('produtos', [])
                impostos = nota.get('impostos', [])
                calculos_itens = []
                
                # Calcular impostos de cada produto
                for i, produto in enumerate(produtos):
                    # Criar item no formato esperado pelo calculador
                    item = {
                        'numero_item': str(i + 1),
                        'descricao': produto.get('descricao', ''),
                        'codigo_produto': produto.get('codigo', ''),
                        'quantidade': float(produto.get('quantidade', 1)),
                        'valor_unitario': float(produto.get('valor_unitario', 0)),
                        'valor_total': float(produto.get('valor_total', 0)),
                        'ncm': produto.get('ncm', ''),
                        'cfop': produto.get('cfop', ''),
                        'uf_origem': nota.get('emitente', {}).get('uf', 'SP'),
                        'uf_destino': nota.get('destinatario', {}).get('uf', 'SP'),
                        'ipi_aliquota': float(impostos[i].get('ipi_aliquota', 0)) if i < len(impostos) else 0,
                        'st_aliquota': 0,  # Será calculado automaticamente
                        'st_base': 0
                    }
                    
                    calculo_item = self.calcular_impostos_item(item)
                    if calculo_item:
                        calculos_itens.append(calculo_item)
            else:
                # Estrutura de itens (formato antigo)
                itens = nota.get('itens', [])
                calculos_itens = []
                
                # Calcular impostos de cada item
                for item in itens:
                    calculo_item = self.calcular_impostos_item(item)
                    if calculo_item:
                        calculos_itens.append(calculo_item)
            
            # Totais da nota
            total_icms = sum(item['icms']['valor'] for item in calculos_itens)
            total_ipi = sum(item['ipi']['valor'] for item in calculos_itens)
            total_pis = sum(item['pis']['valor'] for item in calculos_itens)
            total_cofins = sum(item['cofins']['valor'] for item in calculos_itens)
            total_st = sum(item['st']['valor'] for item in calculos_itens)
            total_impostos = sum(item['total_impostos'] for item in calculos_itens)
            
            # Obter dados do cabeçalho
            cabecalho = nota.get('cabecalho', {})
            totais = nota.get('totais', {})
            
            return {
                'nota_id': cabecalho.get('numero', nota.get('numero', '')),
                'data_emissao': cabecalho.get('data_emissao', nota.get('data_emissao', '')),
                'valor_total_nota': float(totais.get('vNF', nota.get('valor_total', 0))),
                'itens': calculos_itens,
                'totais': {
                    'icms': total_icms,
                    'ipi': total_ipi,
                    'pis': total_pis,
                    'cofins': total_cofins,
                    'st': total_st,
                    'total_impostos': total_impostos
                },
                'resumo_st': self.gerar_resumo_st(calculos_itens)
            }
            
        except Exception as e:
            logger.error(f"Erro ao calcular impostos da nota: {e}")
            return {}
    
    def gerar_resumo_st(self, calculos_itens: List[Dict]) -> Dict:
        """
        Gera resumo detalhado de ST por item
        
        Args:
            calculos_itens: Lista de cálculos de itens
            
        Returns:
            Resumo de ST
        """
        try:
            resumo = {
                'itens_com_st': [],
                'total_st_por_quantidade': Decimal('0.00'),
                'total_ajustes': Decimal('0.00'),
                'itens_maior_st': []
            }
            
            for item in calculos_itens:
                if item['st']['valor'] > 0:
                    resumo['itens_com_st'].append({
                        'item_id': item['item_id'],
                        'descricao': item['descricao'],
                        'quantidade': item['quantidade'],
                        'st_valor': item['st']['valor'],
                        'st_ajuste': item['st']['ajuste_quantidade']
                    })
                    
                    resumo['total_st_por_quantidade'] += item['st']['valor']
                    resumo['total_ajustes'] += item['st']['ajuste_quantidade']
            
            # Top 5 itens com maior ST
            itens_ordenados = sorted(
                resumo['itens_com_st'], 
                key=lambda x: x['st_valor'], 
                reverse=True
            )[:5]
            
            resumo['itens_maior_st'] = itens_ordenados
            
            return resumo
            
        except Exception as e:
            logger.error(f"Erro ao gerar resumo ST: {e}")
            return {}
    
    def formatar_moeda(self, valor: Decimal) -> str:
        """Formata valor como moeda brasileira"""
        return f"R$ {valor:.2f}".replace('.', ',')
    
    def formatar_percentual(self, valor: Decimal) -> str:
        """Formata valor como percentual"""
        return f"{valor:.2f}%".replace('.', ',')
