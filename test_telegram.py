#!/usr/bin/env python3
"""
Test Telegram Bot
Verifica che il bot Telegram sia configurato correttamente
"""

import requests
from dotenv import load_dotenv
import os

def test_telegram():
    load_dotenv()
    
    token = os.getenv('TELEGRAM_TOKEN')
    chat_id = os.getenv('TELEGRAM_CHATID')
    
    if not token or not chat_id:
        print("❌ Credenziali Telegram mancanti nel file .env")
        print("🔧 Setup richiesto:")
        print("   1. Crea bot con @BotFather")
        print("   2. Ottieni TOKEN")
        print("   3. Manda messaggio al bot e ottieni CHAT_ID da:")
        print(f"      https://api.telegram.org/bot{{TOKEN}}/getUpdates")
        return False
    
    try:
        # Test bot info
        print("🤖 Verifica bot...")
        url = f"https://api.telegram.org/bot{token}/getMe"
        response = requests.get(url, timeout=10)
        
        if response.status_code != 200:
            print(f"❌ Errore bot: {response.status_code}")
            return False
        
        bot_info = response.json()
        if not bot_info.get('ok'):
            print(f"❌ Bot non valido: {bot_info}")
            return False
        
        bot_name = bot_info['result']['username']
        print(f"✅ Bot trovato: @{bot_name}")
        
        # Test invio messaggio
        print("📤 Test invio messaggio...")
        url = f"https://api.telegram.org/bot{token}/sendMessage"
        data = {
            "chat_id": chat_id,
            "text": "✅ Test Nike Clickday Bot - Configurazione OK!"
        }
        
        response = requests.post(url, data=data, timeout=10)
        
        if response.status_code != 200:
            print(f"❌ Errore invio: {response.status_code}")
            return False
        
        result = response.json()
        if not result.get('ok'):
            print(f"❌ Invio fallito: {result}")
            if 'description' in result:
                print(f"   Errore: {result['description']}")
            return False
        
        print("✅ Telegram configurato correttamente!")
        print("📱 Messaggio di test inviato")
        return True
        
    except requests.exceptions.Timeout:
        print("❌ Timeout connessione Telegram")
        return False
        
    except Exception as e:
        print(f"❌ Errore Telegram: {e}")
        return False

if __name__ == "__main__":
    success = test_telegram()
    exit(0 if success else 1)