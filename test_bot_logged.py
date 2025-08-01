#!/usr/bin/env python3
"""
Test Bot Nike - Modalità Già Loggato
Testa il bot senza login automatico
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

# Prodotti per test (usa prodotti economici!)
TEST_PRODUCTS = [
    {
        "url": "https://www.nike.com/it/t/calze-da-training-everyday-lightweight-di-media-lunghezza-nprtVC/SX7676-010",
        "sizes": ["42-46", "38-42", "L"],
        "max_price": 25.0,
        "name": "Nike Socks Test",
        "color": None
    }
]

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
    filename = f"test_logged_{reason}_{ts}.png"
    driver.save_screenshot(filename)
    log.info(f"📸 Screenshot: {filename}")

def check_login_status(driver):
    """Verifica se l'utente è loggato"""
    try:
        driver.get("https://www.nike.com/it")
        time.sleep(3)
        
        login_indicators = [
            "//a[contains(@href, 'member')]",
            "//a[contains(@href, 'profile')]",
            "//button[contains(text(), 'Account')]",
            "//a[contains(text(), 'Account')]",
            "//div[contains(@class, 'user-menu')]"
        ]
        
        for indicator in login_indicators:
            try:
                element = driver.find_element(By.XPATH, indicator)
                if element.is_displayed():
                    log.info("✅ Utente loggato")
                    return True
            except:
                continue
        
        log.warning("⚠️ Utente non loggato")
        screenshot(driver, "not_logged")
        return False
        
    except Exception as e:
        log.error(f"❌ Errore verifica login: {e}")
        return False

def test_price_parsing(driver):
    """Test parsing prezzo"""
    selectors = [
        "[data-test='product-price']",
        ".product-price",
        ".price"
    ]
    
    for selector in selectors:
        try:
            element = driver.find_element(By.CSS_SELECTOR, selector)
            price_text = element.text.strip()
            log.info(f"💰 Prezzo trovato con '{selector}': {price_text}")
            return True
        except:
            continue
    
    log.warning("💰 Prezzo non trovato con nessun selettore")
    screenshot(driver, "price_not_found")
    return False

def test_size_selection(driver, sizes):
    """Test selezione taglie"""
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.common.exceptions import TimeoutException, NoSuchElementException

    wait = WebDriverWait(driver, 10)

    try:
        # Attendi che il contenitore delle taglie sia visibile
        size_container_xpath = "//fieldset[contains(., 'Seleziona la taglia') or contains(., 'Select Size')]"
        wait.until(EC.presence_of_element_located((By.XPATH, size_container_xpath)))
        log.info("✅ Contenitore taglie trovato.")

        for size in sizes:
            size_selector_format = str(size).replace('.', '-')
            
            selectors_to_try = [
                (By.CSS_SELECTOR, f"label[for='skuAndSize-{size_selector_format}']"),
                (By.XPATH, f"//label[contains(., 'EU {size}') and not(contains(@class, 'disabled'))]"),
                (By.XPATH, f"//label[@aria-label='EU {size}' and not(contains(@class, 'disabled'))]")
            ]

            for by, selector_str in selectors_to_try:
                try:
                    log.info(f"🔍 Tentativo selezione taglia {size} con selettore: {selector_str}")
                    elements = driver.find_elements(by, selector_str)
                    
                    if elements and elements[0].is_displayed():
                        element_to_click = elements[0]
                        
                        input_id = element_to_click.get_attribute('for')
                        if input_id:
                            associated_input = driver.find_element(By.ID, input_id)
                            if not associated_input.is_enabled():
                                log.warning(f"👟 Taglia {size} trovata ma disabilitata.")
                                continue

                        driver.execute_script("arguments[0].scrollIntoView(true);", element_to_click)
                        time.sleep(0.5)
                        driver.execute_script("arguments[0].click();", element_to_click)
                        
                        log.info(f"👟 Taglia {size} selezionata con successo!")
                        return True
                except:
                    continue

        log.warning("❌ Nessuna taglia disponibile trovata")
        screenshot(driver, "sizes_not_found")
        return False
        
    except Exception as e:
        log.error(f"❌ Errore selezione taglia: {e}")
        return False

def test_add_to_cart_button(driver):
    """Test bottone carrello"""
    selectors = [
        "//button[contains(.,'Aggiungi al carrello')]",
        "//button[contains(.,'Add to Cart')]",
        "//input[@value='Aggiungi al carrello']",
        "//button[@data-test='add-to-cart']"
    ]
    
    for selector in selectors:
        try:
            if selector.startswith("//"):
                element = driver.find_element(By.XPATH, selector)
            else:
                element = driver.find_element(By.CSS_SELECTOR, selector)
            
            enabled = element.is_enabled()
            log.info(f"🛒 Bottone carrello trovato: {selector} (abilitato: {enabled})")
            return True
        except:
            continue
    
    log.warning("🛒 Bottone carrello non trovato")
    screenshot(driver, "cart_button_not_found")
    return False

def test_product(driver, product):
    """Test completo su prodotto"""
    log.info(f"🧪 Test prodotto: {product['name']}")
    log.info(f"🔗 URL: {product['url']}")
    
    try:
        driver.get(product["url"])
        time.sleep(3)

        # Gestisci banner cookie
        try:
            cookie_button = driver.find_element(By.XPATH, "//button[contains(text(), 'Accetta tutti') or contains(text(), 'Accept All')]")
            cookie_button.click()
            log.info("🍪 Banner cookie gestito")
            time.sleep(1)
        except:
            log.info("🍪 Nessun banner cookie trovato o già accettato.")
        
        # Test elementi pagina
        price_ok = test_price_parsing(driver)
        size_ok = test_size_selection(driver, product["sizes"])
        cart_ok = test_add_to_cart_button(driver)
        
        success = price_ok and size_ok and cart_ok
        
        log.info(f"📊 Risultato test: {'✅ PASS' if success else '❌ FAIL'}")
        log.info(f"   Prezzo: {'✅' if price_ok else '❌'}")
        log.info(f"   Taglie: {'✅' if size_ok else '❌'}")
        log.info(f"   Carrello: {'✅' if cart_ok else '❌'}")
        
        if success:
            screenshot(driver, "test_success")
        
        return success
        
    except Exception as e:
        log.error(f"❌ Errore test prodotto: {e}")
        screenshot(driver, "test_error")
        return False

def main():
    """Test principale"""
    log.info("🧪 Test Bot Nike - Modalità Già Loggato")
    
    driver = None
    try:
        driver = setup_driver()
        
        # Verifica login
        if not check_login_status(driver):
            log.info("🔐 ISTRUZIONI:")
            log.info("   1. Fai login manualmente su https://www.nike.com/it")
            log.info("   2. Torna qui e premi INVIO")
            input("Premi INVIO quando hai fatto login...")
            
            if not check_login_status(driver):
                log.error("❌ Login non verificato")
                return False
        
        success_count = 0
        
        for product in TEST_PRODUCTS:
            if test_product(driver, product):
                success_count += 1
            log.info("=" * 50)
        
        log.info(f"🏁 Test completato: {success_count}/{len(TEST_PRODUCTS)} prodotti OK")
        
        if success_count == len(TEST_PRODUCTS):
            log.info("✅ Tutti i test sono passati! Bot pronto per uso reale")
        else:
            log.warning("❌ Alcuni test falliti - verifica selettori")
        
        return success_count == len(TEST_PRODUCTS)
        
    except Exception as e:
        log.error(f"❌ Errore fatale test: {e}")
        return False
        
    finally:
        if driver:
            driver.quit()

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1) 