"""
Módulo de Gerenciamento de Exportação
Exporta dados para diferentes formatos
"""

import pandas as pd
from typing import List, Dict, Any
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class ExportManager:
    """Gerencia exportação de dados para diferentes formatos"""
    
    def __init__(self):
        self.supported_formats = ['xlsx', 'csv', 'json']
    
    def export_to_excel(self, data: List[Dict[str, Any]], file_path: str) -> bool:
        """Exporta dados para Excel"""
        try:
            df = pd.DataFrame(data)
            
            # Formata colunas numéricas
            numeric_columns = ['valor_total', 'valor_unitario', 'quantidade', 
                              'icms_valor', 'icms_st', 'ipi_valor', 'pis_valor', 'cofins_valor']
            
            for col in numeric_columns:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce')
            
            # Adiciona metadados
            with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='Dados', index=False)
                
                # Cria aba de resumo
                summary_data = self._create_summary(data)
                summary_df = pd.DataFrame([summary_data])
                summary_df.to_excel(writer, sheet_name='Resumo', index=False)
            
            logger.info(f"Dados exportados para Excel: {file_path}")
            return True
            
        except Exception as e:
            logger.error(f"Erro ao exportar para Excel: {str(e)}")
            return False
    
    def export_to_csv(self, data: List[Dict[str, Any]], file_path: str, delimiter: str = ',') -> bool:
        """Exporta dados para CSV"""
        try:
            df = pd.DataFrame(data)
            df.to_csv(file_path, index=False, sep=delimiter, encoding='utf-8-sig')
            
            logger.info(f"Dados exportados para CSV: {file_path}")
            return True
            
        except Exception as e:
            logger.error(f"Erro ao exportar para CSV: {str(e)}")
            return False
    
    def export_to_json(self, data: List[Dict[str, Any]], file_path: str) -> bool:
        """Exporta dados para JSON"""
        try:
            import json
            
            # Adiciona metadados
            export_data = {
                'metadata': {
                    'export_date': datetime.now().isoformat(),
                    'total_records': len(data),
                    'version': '1.0'
                },
                'data': data
            }
            
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Dados exportados para JSON: {file_path}")
            return True
            
        except Exception as e:
            logger.error(f"Erro ao exportar para JSON: {str(e)}")
            return False
    
    def _create_summary(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Cria resumo dos dados exportados"""
        if not data:
            return {}
        
        df = pd.DataFrame(data)
        
        summary = {
            'Data Exportação': datetime.now().strftime('%d/%m/%Y %H:%M:%S'),
            'Total de Registros': len(data),
            'Total de Notas': len(df['numero_nf'].unique()) if 'numero_nf' in df.columns else 0,
            'Total de Produtos Únicos': len(df['codigo'].unique()) if 'codigo' in df.columns else 0
        }
        
        # Calcula totais monetários
        numeric_columns = ['valor_total', 'icms_valor', 'icms_st', 'ipi_valor', 'pis_valor', 'cofins_valor']
        
        for col in numeric_columns:
            if col in df.columns:
                try:
                    total = df[col].apply(lambda x: float(x) if x else 0).sum()
                    summary[f'Total {col.replace("_", " ").title()}'] = f"R$ {total:.2f}"
                except:
                    summary[f'Total {col.replace("_", " ").title()}'] = "R$ 0,00"
        
        return summary
    
    def get_export_formats(self) -> List[str]:
        """Retorna formatos suportados"""
        return self.supported_formats.copy()
    
    def validate_export_data(self, data: List[Dict[str, Any]]) -> bool:
        """Valida dados antes da exportação"""
        if not data:
            logger.warning("Nenhum dado para exportar")
            return False
        
        if not isinstance(data, list):
            logger.error("Dados devem ser uma lista")
            return False
        
        if not all(isinstance(item, dict) for item in data):
            logger.error("Todos os itens devem ser dicionários")
            return False
        
        return True
    
    def create_export_filename(self, base_name: str, format: str) -> str:
        """Cria nome de arquivo para exportação"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        return f"{base_name}_{timestamp}.{format}"
