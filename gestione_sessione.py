#!/usr/bin/env python3
"""
Gestione Sessione Nike Bot
Script per gestire la sessione di Chrome salvata
"""

import os
import shutil
import logging
from datetime import datetime

# Setup logging
logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)

def get_session_path():
    """Restituisce il percorso della sessione"""
    return os.path.join(os.getcwd(), "nike_session")

def check_session_exists():
    """Verifica se esiste una sessione salvata"""
    session_path = get_session_path()
    if os.path.exists(session_path):
        # Controlla se ci sono file di sessione
        session_files = [
            "Default/Cookies",
            "Default/Login Data",
            "Default/Web Data",
            "Default/Preferences"
        ]
        
        existing_files = []
        for file in session_files:
            full_path = os.path.join(session_path, file)
            if os.path.exists(full_path):
                existing_files.append(file)
        
        if existing_files:
            log.info(f"✅ Sessione trovata con {len(existing_files)} file")
            return True
        else:
            log.info("⚠️ Cartella sessione vuota")
            return False
    else:
        log.info("❌ Nessuna sessione trovata")
        return False

def backup_session():
    """Crea backup della sessione"""
    session_path = get_session_path()
    if not os.path.exists(session_path):
        log.error("❌ Nessuna sessione da salvare")
        return False
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_path = f"nike_session_backup_{timestamp}"
    
    try:
        shutil.copytree(session_path, backup_path)
        log.info(f"✅ Backup sessione creato: {backup_path}")
        return True
    except Exception as e:
        log.error(f"❌ Errore backup sessione: {e}")
        return False

def restore_session(backup_name):
    """Ripristina sessione da backup"""
    if not os.path.exists(backup_name):
        log.error(f"❌ Backup {backup_name} non trovato")
        return False
    
    session_path = get_session_path()
    
    try:
        # Rimuovi sessione corrente se esiste
        if os.path.exists(session_path):
            shutil.rmtree(session_path)
        
        # Ripristina backup
        shutil.copytree(backup_name, session_path)
        log.info(f"✅ Sessione ripristinata da: {backup_name}")
        return True
    except Exception as e:
        log.error(f"❌ Errore ripristino sessione: {e}")
        return False

def clear_session():
    """Cancella sessione salvata"""
    session_path = get_session_path()
    
    if not os.path.exists(session_path):
        log.info("ℹ️ Nessuna sessione da cancellare")
        return True
    
    try:
        shutil.rmtree(session_path)
        log.info("✅ Sessione cancellata")
        return True
    except Exception as e:
        log.error(f"❌ Errore cancellazione sessione: {e}")
        return False

def list_backups():
    """Lista tutti i backup disponibili"""
    current_dir = os.getcwd()
    backups = []
    
    for item in os.listdir(current_dir):
        if item.startswith("nike_session_backup_"):
            backups.append(item)
    
    if backups:
        log.info("📋 Backup disponibili:")
        for backup in sorted(backups):
            # Ottieni info backup
            backup_path = os.path.join(current_dir, backup)
            if os.path.exists(backup_path):
                stat = os.stat(backup_path)
                size_mb = stat.st_size / (1024 * 1024)
                date = datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S')
                log.info(f"   {backup} ({size_mb:.1f} MB) - {date}")
    else:
        log.info("ℹ️ Nessun backup trovato")
    
    return backups

def session_info():
    """Mostra informazioni sulla sessione"""
    session_path = get_session_path()
    
    log.info("📊 INFORMAZIONI SESSIONE")
    log.info("=" * 40)
    
    if not os.path.exists(session_path):
        log.info("❌ Nessuna sessione trovata")
        return
    
    # Dimensione sessione
    total_size = 0
    file_count = 0
    
    for root, dirs, files in os.walk(session_path):
        for file in files:
            file_path = os.path.join(root, file)
            try:
                total_size += os.path.getsize(file_path)
                file_count += 1
            except:
                pass
    
    size_mb = total_size / (1024 * 1024)
    log.info(f"📁 Percorso: {session_path}")
    log.info(f"📄 File: {file_count}")
    log.info(f"💾 Dimensione: {size_mb:.1f} MB")
    
    # Controlla file importanti
    important_files = [
        "Default/Cookies",
        "Default/Login Data", 
        "Default/Web Data",
        "Default/Preferences"
    ]
    
    log.info("\n🔍 File di sessione:")
    for file in important_files:
        full_path = os.path.join(session_path, file)
        if os.path.exists(full_path):
            size = os.path.getsize(full_path) / 1024  # KB
            log.info(f"   ✅ {file} ({size:.1f} KB)")
        else:
            log.info(f"   ❌ {file} (mancante)")

def main():
    """Menu principale"""
    import sys
    
    if len(sys.argv) < 2:
        print("🔧 Gestione Sessione Nike Bot")
        print("=" * 40)
        print("Comandi disponibili:")
        print("  info     - Mostra info sessione")
        print("  check    - Verifica sessione")
        print("  backup   - Crea backup")
        print("  restore  - Ripristina backup")
        print("  clear    - Cancella sessione")
        print("  list     - Lista backup")
        print("  help     - Mostra questo aiuto")
        return
    
    command = sys.argv[1].lower()
    
    if command == "info":
        session_info()
    elif command == "check":
        if check_session_exists():
            print("✅ Sessione valida trovata")
        else:
            print("❌ Nessuna sessione valida")
    elif command == "backup":
        if backup_session():
            print("✅ Backup creato con successo")
        else:
            print("❌ Errore creazione backup")
    elif command == "restore":
        if len(sys.argv) < 3:
            print("❌ Specifica nome backup: python gestione_sessione.py restore <nome_backup>")
            return
        backup_name = sys.argv[2]
        if restore_session(backup_name):
            print("✅ Sessione ripristinata con successo")
        else:
            print("❌ Errore ripristino sessione")
    elif command == "clear":
        if clear_session():
            print("✅ Sessione cancellata")
        else:
            print("❌ Errore cancellazione sessione")
    elif command == "list":
        list_backups()
    elif command == "help":
        main()
    else:
        print(f"❌ Comando sconosciuto: {command}")
        main()

if __name__ == "__main__":
    main() 