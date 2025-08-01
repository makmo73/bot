#!/usr/bin/env python3
"""
Test Gmail Connection per 2FA
Verifica che la configurazione Gmail sia corretta
"""

import imaplib
from dotenv import load_dotenv
import os

def test_gmail():
    load_dotenv()
    
    gmail_user = os.getenv('GMAIL_USER')
    gmail_pass = os.getenv('GMAIL_PASS')
    
    if not gmail_user or not gmail_pass:
        print("❌ Credenziali Gmail mancanti nel file .env")
        return False
    
    try:
        print("🔗 Connessione a Gmail...")
        mail = imaplib.IMAP4_SSL('imap.gmail.com')
        mail.login(gmail_user, gmail_pass)
        
        print("📧 Verifica inbox...")
        mail.select('inbox')
        
        result, data = mail.search(None, 'ALL')
        email_count = len(data[0].split()) if data[0] else 0
        
        mail.close()
        mail.logout()
        
        print(f"✅ Gmail configurato correttamente!")
        print(f"📊 Email in inbox: {email_count}")
        return True
        
    except imaplib.IMAP4.error as e:
        print(f"❌ Errore autenticazione Gmail: {e}")
        print("🔧 Verifica:")
        print("   1. Email corretta")
        print("   2. Password app (16 caratteri) e non password normale")
        print("   3. 2FA attivato su Google")
        print("   4. IMAP abilitato")
        return False
        
    except Exception as e:
        print(f"❌ Errore Gmail generico: {e}")
        return False

if __name__ == "__main__":
    success = test_gmail()
    exit(0 if success else 1)