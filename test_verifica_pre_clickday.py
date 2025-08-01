#!/usr/bin/env python3
"""
Test Verifica Pre-Clickday
Testa la verifica automatica del sito 30 min prima del clickday
"""

import time
import logging
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from dotenv import load_dotenv

# Carica configurazione
load_dotenv()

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
    
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-background-timer-throttling')
    options.add_argument('--disable-backgrounding-occluded-windows')
    options.add_argument('--disable-renderer-backgrounding')
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    driver.implicitly_wait(10)
    return driver

def screenshot(driver, reason):
    """Salva screenshot"""
    ts = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"verifica_{reason}_{ts}.png"
    driver.save_screenshot(filename)
    log.info(f"📸 Screenshot: {filename}")

def test_site_integrity(driver):
    """Test integrità sito Nike"""
    log.info("🔍 TEST INTEGRITÀ SITO NIKE")
    
    verification_results = {
        "homepage": False,
        "price_selectors": False,
        "size_selectors": False,
        "cart_selectors": False,
        "login_detection": False
    }
    
    try:
        # Test 1: Homepage Nike
        log.info("📄 Test homepage Nike...")
        driver.get("https://www.nike.com/it")
        time.sleep(3)
        
        homepage_indicators = [
            "//a[contains(@href, 'member')]",
            "//a[contains(@href, 'profile')]",
            "//button[contains(text(), 'Account')]",
            "//a[contains(text(), 'Account')]"
        ]
        
        for indicator in homepage_indicators:
            try:
                element = driver.find_element(By.XPATH, indicator)
                if element.is_displayed():
                    verification_results["homepage"] = True
                    log.info("✅ Homepage Nike OK")
                    break
            except:
                continue
        
        # Test 2: Pagina prodotto
        log.info("🛍️ Test pagina prodotto...")
        test_url = "https://www.nike.com/it/t/calze-da-training-everyday-lightweight-di-media-lunghezza-nprtVC/SX7676-010"
        driver.get(test_url)
        time.sleep(3)
        
        # Gestisci cookie
        try:
            cookie_button = driver.find_element(By.XPATH, "//button[contains(text(), 'Accetta tutti') or contains(text(), 'Accept All')]")
            cookie_button.click()
            time.sleep(1)
        except:
            pass
        
        # Test 3: Selettori prezzi
        log.info("💰 Test selettori prezzi...")
        price_selectors = [
            "[data-test='product-price']",
            ".product-price",
            ".price",
            "[data-testid='product-price']"
        ]
        
        for selector in price_selectors:
            try:
                element = driver.find_element(By.CSS_SELECTOR, selector)
                if element.text.strip():
                    verification_results["price_selectors"] = True
                    log.info(f"✅ Selettore prezzi OK: {selector}")
                    break
            except:
                continue
        
        # Test 4: Selettori taglie
        log.info("👟 Test selettori taglie...")
        try:
            wait = WebDriverWait(driver, 10)
            size_container_xpath = "//fieldset[contains(., 'Seleziona la taglia') or contains(., 'Select Size')]"
            wait.until(EC.presence_of_element_located((By.XPATH, size_container_xpath)))
            verification_results["size_selectors"] = True
            log.info("✅ Selettori taglie OK")
        except:
            log.warning("⚠️ Selettori taglie potrebbero essere cambiati")
        
        # Test 5: Selettori carrello
        log.info("🛒 Test selettori carrello...")
        cart_selectors = [
            "//button[contains(.,'Aggiungi al carrello')]",
            "//button[contains(.,'Add to Cart')]",
            "//input[@value='Aggiungi al carrello']",
            "//button[@data-test='add-to-cart']"
        ]
        
        for selector in cart_selectors:
            try:
                element = driver.find_element(By.XPATH, selector)
                if element.is_displayed():
                    verification_results["cart_selectors"] = True
                    log.info(f"✅ Selettore carrello OK: {selector}")
                    break
            except:
                continue
        
        # Test 6: Rilevamento login
        log.info("🔐 Test rilevamento login...")
        driver.get("https://www.nike.com/it")
        time.sleep(2)
        
        login_indicators = [
            "//a[contains(@href, 'member')]",
            "//a[contains(@href, 'profile')]",
            "//button[contains(text(), 'Account')]",
            "//a[contains(text(), 'Account')]"
        ]
        
        for indicator in login_indicators:
            try:
                element = driver.find_element(By.XPATH, indicator)
                if element.is_displayed():
                    verification_results["login_detection"] = True
                    log.info("✅ Rilevamento login OK")
                    break
            except:
                continue
        
        # Risultati finali
        success_count = sum(verification_results.values())
        total_tests = len(verification_results)
        
        log.info("=" * 60)
        log.info("📊 RISULTATI VERIFICA INTEGRITÀ SITO")
        log.info("=" * 60)
        
        for test, result in verification_results.items():
            status = "✅ PASS" if result else "❌ FAIL"
            log.info(f"   {test}: {status}")
        
        log.info(f"   Totale: {success_count}/{total_tests} test passati")
        
        if success_count >= total_tests * 0.8:  # 80% successo
            log.info("🎉 SITO VERIFICATO - Pronto per clickday!")
            screenshot(driver, "verification_success")
            return True
        else:
            log.error("❌ SITO MODIFICATO - Verifica manuale richiesta!")
            screenshot(driver, "verification_failed")
            return False
            
    except Exception as e:
        log.error(f"❌ Errore verifica integrità sito: {e}")
        screenshot(driver, "verification_error")
        return False

def main():
    """Test principale"""
    log.info("🧪 Test Verifica Pre-Clickday")
    
    driver = None
    try:
        driver = setup_driver()
        
        # Test integrità sito
        success = test_site_integrity(driver)
        
        if success:
            log.info("✅ Test verifica completato con successo!")
        else:
            log.error("❌ Test verifica fallito - controlla i log")
        
        return success
        
    except Exception as e:
        log.error(f"❌ Errore fatale test: {e}")
        return False
        
    finally:
        if driver:
            driver.quit()

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1) 