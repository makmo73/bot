@echo off
echo ========================================
echo    NIKE CLICKDAY BOT - AVVIO RAPIDO
echo ========================================
echo.

REM Attiva ambiente virtuale
call nike_bot_env\Scripts\activate

REM Verifica configurazione
echo Verificando configurazione...
python -c "from dotenv import load_dotenv; import os; load_dotenv(); print('Configurazione OK' if os.getenv('NIKE_EMAIL') else 'Configura .env')"

echo.
echo ========================================
echo    ISTRUZIONI CLICKDAY:
echo ========================================
echo 1. Assicurati di essere loggato su Nike
echo 2. Il bot partirà automaticamente
echo 3. Premi CTRL+C per fermare
echo.
echo ========================================
echo.

REM Avvia bot
python nike_clickday_bot.py

pause 