@echo off
echo ========================================
echo    DEPLOY PARA GITHUB - PROCESSADOR XML
echo ========================================
echo.

echo [1/6] Inicializando repositorio Git...
git init
if %errorlevel% neq 0 (
    echo ERRO: Falha ao inicializar Git
    pause
    exit /b 1
)

echo [2/6] Configurando repositorio remoto...
git remote add origin https://github.com/gustaa03/PROCESSADOR-DE-XML.git
if %errorlevel% neq 0 (
    echo ERRO: Falha ao configurar remote
    pause
    exit /b 1
)

echo [3/6] Criando arquivo .gitignore...
echo # Python
echo __pycache__/
echo *.py[cod]
echo *$py.class
echo *.so
echo .Python
echo build/
echo develop-eggs/
echo dist/
echo downloads/
echo eggs/
echo .eggs/
echo lib/
echo lib64/
echo parts/
echo sdist/
echo var/
echo wheels/
echo *.egg-info/
echo .installed.cfg
echo *.egg
echo MANIFEST
echo.
echo # PyInstaller
echo *.manifest
echo *.spec
echo.
echo # Installer logs
echo pip-log.txt
echo pip-delete-this-directory.txt
echo.
echo # Unit test / coverage reports
echo htmlcov/
echo .tox/
echo .coverage
echo .coverage.*
echo .cache
echo nosetests.xml
echo coverage.xml
echo *.cover
echo .hypothesis/
echo .pytest_cache/
echo.
echo # Environments
echo .env
echo .venv
echo env/
echo venv/
echo ENV/
echo env.bak/
echo venv.bak/
echo.
echo # IDE
echo .vscode/
echo .idea/
echo *.swp
echo *.swo
echo *~
echo.
echo # OS
echo .DS_Store
echo Thumbs.db
echo.
echo # Project specific
echo *.xml
echo *.xlsx
echo *.xls
echo test_*.png
echo > .gitignore

echo [4/6] Adicionando arquivos ao Git...
git add .
if %errorlevel% neq 0 (
    echo ERRO: Falha ao adicionar arquivos
    pause
    exit /b 1
)

echo [5/6] Fazendo commit inicial...
git commit -m "Initial commit: Processador de XMLs NFe/CTe

- Interface principal com carregamento de XMLs
- Processamento e análise de dados fiscais
- Exportação para Excel
- Módulo de análise de impostos
- Visualização de DANFE
- Cálculos de ICMS, IPI, PIS, COFINS e ST
- Interface moderna e responsiva"
if %errorlevel% neq 0 (
    echo ERRO: Falha ao fazer commit
    pause
    exit /b 1
)

echo [6/6] Enviando para GitHub...
git branch -M main
git push -u origin main
if %errorlevel% neq 0 (
    echo ERRO: Falha ao enviar para GitHub
    echo Verifique suas credenciais Git
    pause
    exit /b 1
)

echo.
echo ========================================
echo    DEPLOY CONCLUIDO COM SUCESSO!
echo ========================================
echo.
echo Repositorio: https://github.com/gustaa03/PROCESSADOR-DE-XML.git
echo.
echo Para futuras atualizacoes, use:
echo   git add .
echo   git commit -m "Sua mensagem"
echo   git push
echo.
pause
