@echo off
chcp 65001 >nul
title BEAUTY INTELLIGENCE (v2.1) - Servidor Uvicorn + Link Publico HTTPS
cd /d "%~dp0.."

python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR CRITICO] Python no esta disponible en el PATH del sistema.
    echo Por favor instale Python 3.12 y asegurese de agregarlo al PATH.
    pause
    exit /b 1
)

if "%1"=="--verify" (
    python verificar.py --stage contracts
    python verificar.py --stage unit
    exit /b %errorlevel%
)

REM Inicia servidor FastAPI (uvicorn src.shared_kernel.entrypoint:app) y tunel Cloudflare HTTPS
python "03_Despliegue\launch_all.py"
if errorlevel 1 (
    echo.
    echo [ERROR] El lanzador finalizo con un error. Revisa el mensaje anterior.
    pause
)
