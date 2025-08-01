@echo off
echo 🤖 Nike Clickday Bot - Avvio Automatico
echo ========================================

echo 🧹 Pulizia processi Chrome precedenti...
taskkill /F /IM chrome.exe /T > nul 2>&1
taskkill /F /IM chromedriver.exe /T > nul 2>&1

REM Controlla se l'ambiente virtuale esiste
if not exist "nike_bot_env" (
    echo ❌ Ambiente virtuale non trovato!
    echo Esegui prima: python setup.py
    pause
    exit /b 1
)

REM Attiva ambiente virtuale
echo ⚡ Attivazione ambiente virtuale...
call nike_bot_env\Scripts\activate.bat

REM Controlla file .env
if not exist ".env" (
    echo ❌ File .env non trovato!
    echo Copia config.env in .env e configura le credenziali
    pause
    exit /b 1
)

REM Menu opzioni
echo.
echo Scegli modalità:
echo 1. Test Bot (senza acquisti)
echo 2. Test Login Nike
echo 3. Test Gmail 2FA
echo 4. Test Telegram
echo 5. Avvio Bot Reale
echo 6. Debug Pagina
echo.
set /p choice="Inserisci numero (1-6): "

if "%choice%"=="1" (
    echo 🧪 Avvio test bot...
    python test_bot.py
) else if "%choice%"=="2" (
    echo 🔐 Test login Nike...
    python nike_clickday_bot.py --test-login
) else if "%choice%"=="3" (
    echo 📧 Test Gmail 2FA...
    python test_gmail.py
) else if "%choice%"=="4" (
    echo 📱 Test Telegram...
    python test_telegram.py
) else if "%choice%"=="5" (
    echo 🚀 Avvio bot reale...
    echo ⚠️  ATTENZIONE: Il bot effettuerà acquisti reali!
    set /p confirm="Sei sicuro? (s/N): "
    if /i "%confirm%"=="s" (
        python nike_clickday_bot.py
    ) else (
        echo Annullato.
    )
) else if "%choice%"=="6" (
    set /p url="Inserisci URL prodotto Nike: "
    echo 🔍 Debug pagina...
    python debug_utils.py debug "%url%"
) else (
    echo ❌ Scelta non valida
)

echo.
echo ✅ Operazione completata
pause