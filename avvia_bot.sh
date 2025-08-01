#!/bin/bash

echo "🤖 Nike Clickday Bot - Avvio Automatico"
echo "========================================"

# Controlla se l'ambiente virtuale esiste
if [ ! -d "nike_bot_env" ]; then
    echo "❌ Ambiente virtuale non trovato!"
    echo "Esegui prima: python setup.py"
    exit 1
fi

# Attiva ambiente virtuale
echo "⚡ Attivazione ambiente virtuale..."
source nike_bot_env/bin/activate

# Controlla file .env
if [ ! -f ".env" ]; then
    echo "❌ File .env non trovato!"
    echo "Copia config.env in .env e configura le credenziali"
    exit 1
fi

# Menu opzioni
echo ""
echo "Scegli modalità:"
echo "1. Test Bot (senza acquisti)"
echo "2. Test Login Nike"
echo "3. Test Gmail 2FA"  
echo "4. Test Telegram"
echo "5. Avvio Bot Reale"
echo "6. Debug Pagina"
echo ""
read -p "Inserisci numero (1-6): " choice

case $choice in
    1)
        echo "🧪 Avvio test bot..."
        python test_bot.py
        ;;
    2)
        echo "🔐 Test login Nike..."
        python nike_clickday_bot.py --test-login
        ;;
    3)
        echo "📧 Test Gmail 2FA..."
        python test_gmail.py
        ;;
    4)
        echo "📱 Test Telegram..."
        python test_telegram.py
        ;;
    5)
        echo "🚀 Avvio bot reale..."
        echo "⚠️  ATTENZIONE: Il bot effettuerà acquisti reali!"
        read -p "Sei sicuro? (s/N): " confirm
        if [[ $confirm == [sS] ]]; then
            python nike_clickday_bot.py
        else
            echo "Annullato."
        fi
        ;;
    6)
        read -p "Inserisci URL prodotto Nike: " url
        echo "🔍 Debug pagina..."
        python debug_utils.py debug "$url"
        ;;
    *)
        echo "❌ Scelta non valida"
        ;;
esac

echo ""
echo "✅ Operazione completata"
read -p "Premi Enter per continuare..."