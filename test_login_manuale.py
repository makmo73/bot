#!/usr/bin/env python3
"""
Test Login Manuale Nike
Script per testare il login manuale e salvare la sessione
"""

import time
import logging
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

# Setup logging
logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)

def setup_driver():
    """Inizializza ChromeDriver per test"""
    options = Options()
    
    # User data directory fisso per salvare sessione
    import os
    session_dir = os.path.join(os.getcwd(), "nike_session")
    if not os.path.exists(session_dir):
        os.makedirs(session_dir)
    
    options.add_argument(f'--user-data-dir={session_dir}')
    options.add_argument('--profile-directory=Default')
    
    # Opzioni per evitare rilevamento bot
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-blink-features=AutomationControlled')
    options.add_argument('--disable-extensions')
    options.add_argument('--disable-background-timer-throttling')
    options.add_argument('--disable-backgrounding-occluded-windows')
    options.add_argument('--disable-renderer-backgrounding')
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    driver.implicitly_wait(10)
    return driver

def screenshot(driver, reason):
    """Salva screenshot"""
    ts = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"login_test_{reason}_{ts}.png"
    driver.save_screenshot(filename)
    log.info(f"📸 Screenshot: {filename}")

def check_login_status(driver):
    """Verifica se l'utente è loggato"""
    try:
        driver.get("https://www.nike.com/it")
        time.sleep(5)
        
        # Gestisci banner cookie se presente
        try:
            cookie_button = driver.find_element(By.XPATH, "//button[contains(text(), 'Accetta tutti') or contains(text(), 'Accept All')]")
            cookie_button.click()
            time.sleep(2)
        except:
            pass
        
        # Cerca indicatori di login
        login_indicators = [
            "//a[contains(@href, 'member')]",
            "//a[contains(@href, 'profile')]",
            "//button[contains(text(), 'Account')]",
            "//a[contains(text(), 'Account')]",
            "//div[contains(@class, 'user-menu')]",
            "//a[contains(@href, 'orders')]",
            "//a[contains(@href, 'wishlist')]",
            "//button[contains(@aria-label, 'Account')]",
            "//div[contains(@class, 'account')]"
        ]
        
        for indicator in login_indicators:
            try:
                elements = driver.find_elements(By.XPATH, indicator)
                for element in elements:
                    if element.is_displayed():
                        log.info(f"✅ Utente loggato - trovato: {indicator}")
                        return True
            except:
                continue
        
        # Controlla URL
        current_url = driver.current_url
        if "login" in current_url.lower() or "signin" in current_url.lower():
            log.warning("⚠️ Reindirizzato a pagina login")
            return False
        
        log.warning("⚠️ Utente non loggato")
        return False
        
    except Exception as e:
        log.error(f"❌ Errore verifica login: {e}")
        return False

def main():
    """Test principale"""
    log.info("🔐 Test Login Manuale Nike")
    log.info("=" * 50)
    
    driver = None
    try:
        driver = setup_driver()
        
        # Prima verifica - dovrebbe essere non loggato
        log.info("🔍 Verifica iniziale...")
        if check_login_status(driver):
            log.info("✅ Già loggato! Sessione salvata funziona")
            screenshot(driver, "already_logged")
        else:
            log.info("ℹ️ Non loggato - procedi con login manuale")
            screenshot(driver, "not_logged")
            
            log.info("\n" + "=" * 50)
            log.info("🔐 ISTRUZIONI LOGIN MANUALE:")
            log.info("=" * 50)
            log.info("1. Vai su https://www.nike.com/it")
            log.info("2. Fai login con le tue credenziali")
            log.info("3. Assicurati di essere nella homepage Nike")
            log.info("4. Torna qui e premi INVIO")
            log.info("=" * 50)
            
            input("Premi INVIO quando hai fatto login...")
            
            # Verifica dopo login
            log.info("🔍 Verifica dopo login...")
            if check_login_status(driver):
                log.info("✅ Login verificato! Sessione salvata")
                screenshot(driver, "login_success")
                
                # Test persistenza sessione
                log.info("🔄 Test persistenza sessione...")
                driver.quit()
                time.sleep(2)
                
                # Riapri con stessa sessione
                driver = setup_driver()
                if check_login_status(driver):
                    log.info("✅ Sessione persistente! Login mantenuto")
                    screenshot(driver, "session_persistent")
                else:
                    log.warning("⚠️ Sessione non persistente")
                    screenshot(driver, "session_not_persistent")
            else:
                log.error("❌ Login non verificato")
                screenshot(driver, "login_failed")
        
        return True
        
    except Exception as e:
        log.error(f"❌ Errore fatale: {e}")
        if driver:
            screenshot(driver, "fatal_error")
        return False
        
    finally:
        if driver:
            driver.quit()

if __name__ == "__main__":
    success = main()
    if success:
        log.info("✅ Test completato con successo!")
    else:
        log.error("❌ Test fallito!")
    exit(0 if success else 1) 