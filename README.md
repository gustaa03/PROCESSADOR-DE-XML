# Processador de XMLs NFe/CTe

Sistema completo para processamento e análise de arquivos XML de Nota Fiscal Eletrônica (NFe) e Conhecimento de Transporte Eletrônico (CTe).

## 🚀 Funcionalidades

### 📋 Processamento de XMLs
- Carregamento múltiplo de arquivos XML
- Extração automática de dados fiscais
- Processamento de produtos e impostos
- Validação de dados

### 📊 Análise de Dados
- Visualização em tabela com colunas congeladas
- Filtros e ordenação
- Detalhamento por item
- Resumo por nota fiscal

### 💰 Cálculo de Impostos
- **ICMS**: Base, alíquota e valor
- **IPI**: Cálculo por produto
- **PIS**: Base e valor
- **COFINS**: Base e valor
- **ICMS ST**: Substituição tributária
- Resumo geral de todos os impostos

### 📄 Visualização DANFE
- Preview da DANFE
- Visualização completa com código de barras
- Detalhes do emitente e destinatário
- Informações dos produtos

### 📤 Exportação
- Exportação para Excel (.xlsx)
- Dados formatados e organizados
- Relatórios personalizáveis

## 🛠️ Tecnologias Utilizadas

- **Python 3.11+**
- **PySide6** - Interface gráfica moderna
- **pandas** - Manipulação de dados
- **openpyxl** - Exportação Excel
- **xml.etree.ElementTree** - Processamento XML

## 📦 Instalação

1. Clone o repositório:
```bash
git clone https://github.com/gustaa03/PROCESSADOR-DE-XML.git
cd PROCESSADOR-DE-XML
```

2. Instale as dependências:
```bash
pip install -r requirements.txt
```

3. Execute o sistema:
```bash
python app.py
```

## 🚀 Scripts de Deploy

### Deploy Inicial
Execute um dos scripts para fazer o primeiro deploy:

**Windows (Batch):**
```cmd
deploy_to_git.bat
```

**PowerShell:**
```powershell
.\deploy_to_git.ps1
```

### Atualizações Futuras
Para atualizar o repositório:
```cmd
update_git.bat
```

## 📁 Estrutura do Projeto

```
PROCESSADOR-DE-XML/
├── app.py                      # Ponto de entrada
├── main_window.py              # Interface principal
├── xml_parser.py               # Parser de XMLs
├── data_processor.py           # Processamento de dados
├── tax_calculator.py           # Cálculos de impostos
├── tax_analysis_window.py      # Análise de impostos
├── danfe_preview.py            # Preview DANFE
├── danfe_completo.py           # DANFE completa
├── export_manager.py           # Exportação Excel
├── frozen_table.py             # Tabela com colunas congeladas
├── ui_components.py            # Componentes de UI
├── requirements.txt            # Dependências
├── deploy_to_git.bat           # Script de deploy inicial
├── deploy_to_git.ps1           # Script PowerShell
├── update_git.bat              # Script de atualização
└── README.md                   # Este arquivo
```

## 🎯 Como Usar

1. **Carregar XMLs**: Clique em "Carregar XML(s)" e selecione os arquivos
2. **Selecionar Campos**: Escolha quais campos deseja processar
3. **Processar**: Clique em "Processar" para analisar os dados
4. **Análise de Impostos**: Use o botão "🧮 Cálculo de Impostos" para ver resumos
5. **Exportar**: Clique em "Exportar" para gerar planilha Excel

## 📊 Recursos da Interface

- **Tema Moderno**: Interface limpa e profissional
- **Tabela Responsiva**: Colunas congeladas para melhor navegação
- **Cards de Resumo**: Visualização rápida dos totais
- **Filtros Avançados**: Busca e organização de dados
- **Exportação Inteligente**: Dados formatados automaticamente

## 🔧 Configurações

O sistema suporta diferentes temas e configurações:
- Tema azul (padrão)
- Tema bege
- Configurações de alíquotas por UF
- Campos personalizáveis

## 📈 Relatórios

- Resumo geral de impostos
- Análise por nota fiscal
- Detalhamento por produto
- Comparativos por período
- Exportação para Excel

## 🤝 Contribuição

1. Faça um fork do projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## 📝 Licença

Este projeto está sob a licença MIT. Veja o arquivo `LICENSE` para mais detalhes.

## 👨‍💻 Autor

**Gustavo** - [@gustaa03](https://github.com/gustaa03)

## 📞 Suporte

Para dúvidas ou sugestões, abra uma issue no repositório.

---

⭐ Se este projeto foi útil para você, considere dar uma estrela!