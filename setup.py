#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Setup Automatico Nike Clickday Bot
Script per configurare automaticamente tutto l'ambiente
"""

import os
import sys
import subprocess
import platform

def run_command(cmd, description):
    """Esegue comando con gestione errori"""
    print(f"--- {description}...")
    try:
        result = subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True)
        print(f"OK: {description} completato")
        return True
    except subprocess.CalledProcessError as e:
        print(f"ERRORE: {description}: {e}")
        if e.stdout:
            print(f"Output: {e.stdout}")
        if e.stderr:
            print(f"Errore: {e.stderr}")
        return False

def check_python():
    """Verifica versione Python"""
    version = sys.version_info
    if version.major == 3 and version.minor >= 8:
        print(f"OK: Python {version.major}.{version.minor}.{version.micro} OK")
        return True
    else:
        print(f"ERRORE: Python {version.major}.{version.minor} non supportato (richiesto 3.8+)")
        return False

def check_chrome():
    """Verifica installazione Chrome"""
    try:
        if platform.system() == "Windows":
            chrome_paths = [
                r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"
            ]
            chrome_found = any(os.path.exists(path) for path in chrome_paths)
        else:
            result = subprocess.run(["which", "google-chrome"], capture_output=True)
            chrome_found = result.returncode == 0
        
        if chrome_found:
            print("OK: Google Chrome trovato")
            return True
        else:
            print("ERRORE: Google Chrome non trovato")
            print("   Scarica da: https://www.google.com/chrome/")
            return False
    except:
        print("ATTENZIONE: Impossibile verificare Chrome")
        return True  # Continua comunque

def create_venv():
    """Crea ambiente virtuale"""
    venv_name = "nike_bot_env"
    
    if os.path.exists(venv_name):
        print(f"INFO: Ambiente virtuale {venv_name} già esistente")
        return True
    
    return run_command(f"python -m venv {venv_name}", "Creazione ambiente virtuale")

def activate_venv_command():
    """Restituisce comando per attivare venv"""
    if platform.system() == "Windows":
        return "nike_bot_env\\Scripts\\activate"
    else:
        return "source nike_bot_env/bin/activate"

def install_requirements():
    """Installa dipendenze"""
    if platform.system() == "Windows":
        pip_cmd = "nike_bot_env\\Scripts\\python.exe -m pip"
    else:
        pip_cmd = "nike_bot_env/bin/pip"
    
    commands = [
        f"{pip_cmd} install --upgrade pip",
        f"{pip_cmd} install -r requirements.txt"
    ]
    
    for cmd in commands:
        if not run_command(cmd, f"Installazione dipendenze"):
            return False
    return True

def setup_config():
    """Setup file configurazione"""
    if os.path.exists('.env'):
        print("INFO: File .env già esistente, non sovrascritto")
        return True
    
    if os.path.exists('config.env'):
        try:
            import shutil
            shutil.copy('config.env', '.env')
            print("OK: File .env creato da template")
            print("ATTENZIONE: Modifica .env con le tue credenziali!")
            return True
        except Exception as e:
            print(f"ERRORE: Errore copia configurazione: {e}")
            return False
    else:
        print("ERRORE: Template config.env non trovato")
        return False

def test_installation():
    """Test installazione"""
    print("\n--- Test installazione...")
    
    if platform.system() == "Windows":
        python_cmd = "nike_bot_env\\Scripts\\python"
    else:
        python_cmd = "nike_bot_env/bin/python"
    
    test_cmd = f'{python_cmd} -c "import selenium, webdriver_manager, requests, dotenv; print("OK: Tutti i moduli importati correttamente")"'
    
    return run_command(test_cmd, "Test moduli Python")

def print_next_steps():
    """Stampa passi successivi"""
    activate_cmd = activate_venv_command()
    
    print("\n" + "="*60)
    print("SETUP COMPLETATO!")
    print("="*60)
    print("\nPROSSIMI PASSI:")
    print("\n1. Attiva ambiente virtuale:")
    print(f"   {activate_cmd}")
    
    print("\n2. Configura credenziali nel file .env:")
    print("   - NIKE_EMAIL e NIKE_PASS")
    print("   - GMAIL_USER e GMAIL_PASS (password app)")
    print("   - TELEGRAM_TOKEN e TELEGRAM_CHATID (opzionale)")
    
    print("\n3. Testa configurazione:")
    print("   python test_gmail.py")
    print("   python test_telegram.py")
    print("   python test_bot.py")
    
    print("\n4. Configura prodotti in nike_clickday_bot.py:")
    print("   - Modifica lista PRODUCTS")
    print("   - Imposta URL, taglie, prezzi max")
    
    print("\n5. Avvia bot:")
    print("   python nike_clickday_bot.py")
    
    print("\nGUIDE UTILI:")
    print("   Gmail 2FA: https://myaccount.google.com")
    print("   Telegram Bot: cerca @BotFather su Telegram")
    
    print("\nATTENZIONE:")
    print("   - Testa sempre su prodotti economici prima!")
    print("   - Rispetta i Terms of Service di Nike")
    print("   - Non condividere mai il file .env")

def main():
    """Setup principale"""
    print("Nike Clickday Bot - Setup Automatico")
    print("="*50)
    
    # Verifica prerequisiti
    if not check_python():
        return False
    
    check_chrome()  # Non bloccante
    
    # Setup ambiente
    steps = [
        ("Ambiente virtuale", create_venv),
        ("Dipendenze", install_requirements),
        ("Configurazione", setup_config),
        ("Test installazione", test_installation)
    ]
    
    for step_name, step_func in steps:
        print(f"\n--- {step_name}...")
        if not step_func():
            print(f"\nERRORE: Setup fallito al passo: {step_name}")
            return False
    
    print_next_steps()
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
