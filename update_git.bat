@echo off
echo ========================================
echo    ATUALIZAR REPOSITORIO GITHUB
echo ========================================
echo.

echo [1/3] Adicionando arquivos modificados...
git add .
if %errorlevel% neq 0 (
    echo ERRO: Falha ao adicionar arquivos
    pause
    exit /b 1
)

echo [2/3] Fazendo commit...
set /p commit_msg="Digite a mensagem do commit: "
git commit -m "%commit_msg%"
if %errorlevel% neq 0 (
    echo ERRO: Falha ao fazer commit
    pause
    exit /b 1
)

echo [3/3] Enviando para GitHub...
git push
if %errorlevel% neq 0 (
    echo ERRO: Falha ao enviar para GitHub
    pause
    exit /b 1
)

echo.
echo ========================================
echo    ATUALIZACAO CONCLUIDA!
echo ========================================
echo.
pause
