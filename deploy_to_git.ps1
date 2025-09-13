# Script PowerShell para Deploy no GitHub
# Processador de XMLs NFe/CTe

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "    DEPLOY PARA GITHUB - PROCESSADOR XML" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

try {
    # [1/6] Inicializar repositório Git
    Write-Host "[1/6] Inicializando repositório Git..." -ForegroundColor Yellow
    git init
    if ($LASTEXITCODE -ne 0) { throw "Falha ao inicializar Git" }

    # [2/6] Configurar repositório remoto
    Write-Host "[2/6] Configurando repositório remoto..." -ForegroundColor Yellow
    git remote add origin https://github.com/gustaa03/PROCESSADOR-DE-XML.git
    if ($LASTEXITCODE -ne 0) { throw "Falha ao configurar remote" }

    # [3/6] Criar .gitignore
    Write-Host "[3/6] Criando arquivo .gitignore..." -ForegroundColor Yellow
    $gitignoreContent = @"
# Python
__pycache__/
*.py[cod]
*`$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg
MANIFEST

# PyInstaller
*.manifest
*.spec

# Installer logs
pip-log.txt
pip-delete-this-directory.txt

# Unit test / coverage reports
htmlcov/
.tox/
.coverage
.coverage.*
.cache
nosetests.xml
coverage.xml
*.cover
.hypothesis/
.pytest_cache/

# Environments
.env
.venv
env/
venv/
ENV/
env.bak/
venv.bak/

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
Thumbs.db

# Project specific
*.xml
*.xlsx
*.xls
test_*.png
"@
    $gitignoreContent | Out-File -FilePath ".gitignore" -Encoding UTF8

    # [4/6] Adicionar arquivos
    Write-Host "[4/6] Adicionando arquivos ao Git..." -ForegroundColor Yellow
    git add .
    if ($LASTEXITCODE -ne 0) { throw "Falha ao adicionar arquivos" }

    # [5/6] Fazer commit
    Write-Host "[5/6] Fazendo commit inicial..." -ForegroundColor Yellow
    $commitMessage = @"
Initial commit: Processador de XMLs NFe/CTe

- Interface principal com carregamento de XMLs
- Processamento e análise de dados fiscais
- Exportação para Excel
- Módulo de análise de impostos
- Visualização de DANFE
- Cálculos de ICMS, IPI, PIS, COFINS e ST
- Interface moderna e responsiva
"@
    git commit -m $commitMessage
    if ($LASTEXITCODE -ne 0) { throw "Falha ao fazer commit" }

    # [6/6] Enviar para GitHub
    Write-Host "[6/6] Enviando para GitHub..." -ForegroundColor Yellow
    git branch -M main
    git push -u origin main
    if ($LASTEXITCODE -ne 0) { throw "Falha ao enviar para GitHub" }

    Write-Host ""
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "    DEPLOY CONCLUÍDO COM SUCESSO!" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "Repositório: https://github.com/gustaa03/PROCESSADOR-DE-XML.git" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Para futuras atualizações, use:" -ForegroundColor Yellow
    Write-Host "  git add ." -ForegroundColor White
    Write-Host "  git commit -m `"Sua mensagem`"" -ForegroundColor White
    Write-Host "  git push" -ForegroundColor White
    Write-Host ""

} catch {
    Write-Host ""
    Write-Host "ERRO: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host ""
    Write-Host "Verifique:" -ForegroundColor Yellow
    Write-Host "1. Se você tem Git instalado" -ForegroundColor White
    Write-Host "2. Se suas credenciais Git estão configuradas" -ForegroundColor White
    Write-Host "3. Se você tem permissão no repositório" -ForegroundColor White
    Write-Host ""
}

Read-Host "Pressione Enter para continuar"
