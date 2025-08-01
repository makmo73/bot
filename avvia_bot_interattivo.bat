@echo off
echo ========================================
echo    NIKE BOT INTERATTIVO - AVVIO
echo ========================================
echo.

REM Attiva ambiente virtuale
call nike_bot_env\Scripts\activate

REM Verifica configurazione
echo Verificando configurazione...
python -c "from dotenv import load_dotenv; import os; load_dotenv(); print('Configurazione OK' if os.getenv('NIKE_EMAIL') else 'Configura .env')"

echo.
echo ========================================
echo    BOT INTERATTIVO - STEP BY STEP
echo ========================================
echo 1. Login manuale (browser si apre automaticamente)
echo 2. Configurazione prodotti (URL, taglie, quantità)
echo 3. Timing clickday (orario di partenza)
echo 4. Verifica preparazione (test automatico)
echo 5. Attesa clickday (pausa automatica)
echo 6. Esecuzione clickday (acquisti automatici)
echo.
echo ========================================
echo.

REM Avvia bot interattivo
python nike_bot_interattivo.py

pause 