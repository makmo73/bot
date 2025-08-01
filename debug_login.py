#!/usr/bin/env python3
"""
Debug Login Nike
Script per testare e debuggare il processo di login
"""

import os
import time
import logging
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
from dotenv import load_dotenv

# Carica configurazione
load_dotenv()

# Setup logging
logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)

def setup_driver():
    """Inizializza ChromeDriver per debug"""
    options = Options()
    
    # User data directory unico per evitare conflitti
    import tempfile
    user_data_dir = tempfile.mkdtemp(prefix='debug_login_')
    options.add_argument(f'--user-data-dir={user_data_dir}')
    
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
    driver.implicitly_wait(10)
    return driver

def screenshot(driver, reason):
    """Salva screenshot"""
    ts = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"debug_{reason}_{ts}.png"
    driver.save_screenshot(filename)
    log.info(f"📸 Screenshot: {filename}")

def debug_login():
    """Debug processo di login"""
    driver = None
    try:
        driver = setup_driver()
        wait = WebDriverWait(driver, 20)
        
        log.info("🔍 Debug login Nike - Avvio...")
        
        # Vai alla pagina di login
        driver.get("https://www.nike.com/it/login")
        time.sleep(3)
        screenshot(driver, "login_page")
        
        # Cerca tutti i possibili campi email
        log.info("🔍 Cercando campo email...")
        email_selectors = [
            (By.NAME, "emailAddress"),
            (By.ID, "emailAddress"),
            (By.CSS_SELECTOR, "input[type='email']"),
            (By.CSS_SELECTOR, "input[placeholder*='email']"),
            (By.CSS_SELECTOR, "input[placeholder*='Email']"),
            (By.XPATH, "//input[@type='email']"),
            (By.XPATH, "//input[contains(@placeholder, 'email')]")
        ]
        
        email_field = None
        for by, selector in email_selectors:
            try:
                elements = driver.find_elements(by, selector)
                if elements:
                    email_field = elements[0]
                    log.info(f"✅ Campo email trovato con: {by} = '{selector}'")
                    break
            except:
                continue
        
        if not email_field:
            log.error("❌ Campo email non trovato")
            screenshot(driver, "email_not_found")
            return False
        
        # Inserisci email
        email_field.clear()
        email_field.send_keys(os.getenv('NIKE_EMAIL', 'test@test.com'))
        log.info("📧 Email inserita")
        time.sleep(2)
        screenshot(driver, "email_entered")
        
        # Cerca campo password
        log.info("🔍 Cercando campo password...")
        password_selectors = [
            (By.NAME, "password"),
            (By.ID, "password"),
            (By.CSS_SELECTOR, "input[type='password']"),
            (By.XPATH, "//input[@type='password']"),
            (By.XPATH, "//input[contains(@placeholder, 'password')]"),
            (By.XPATH, "//input[contains(@placeholder, 'Password')]")
        ]
        
        password_field = None
        for by, selector in password_selectors:
            try:
                elements = driver.find_elements(by, selector)
                if elements:
                    password_field = elements[0]
                    log.info(f"✅ Campo password trovato con: {by} = '{selector}'")
                    break
            except:
                continue
        
        if not password_field:
            log.error("❌ Campo password non trovato")
            screenshot(driver, "password_not_found")
            return False
        
        # Inserisci password
        password_field.clear()
        password_field.send_keys(os.getenv('NIKE_PASS', 'testpass'))
        log.info("🔑 Password inserita")
        time.sleep(2)
        screenshot(driver, "password_entered")
        
        # Cerca bottone login
        log.info("🔍 Cercando bottone login...")
        login_selectors = [
            (By.XPATH, "//input[@type='button' and @value='ACCEDI']"),
            (By.XPATH, "//button[contains(text(), 'ACCEDI')]"),
            (By.XPATH, "//input[@type='submit' and @value='ACCEDI']"),
            (By.CSS_SELECTOR, "button[type='submit']"),
            (By.CSS_SELECTOR, "input[type='submit']"),
            (By.XPATH, "//button[contains(text(), 'Login')]"),
            (By.XPATH, "//button[contains(text(), 'Sign In')]")
        ]
        
        login_btn = None
        for by, selector in login_selectors:
            try:
                elements = driver.find_elements(by, selector)
                if elements:
                    login_btn = elements[0]
                    log.info(f"✅ Bottone login trovato con: {by} = '{selector}'")
                    break
            except:
                continue
        
        if not login_btn:
            log.error("❌ Bottone login non trovato")
            screenshot(driver, "login_button_not_found")
            return False
        
        # Click login
        log.info("🖱️ Click su bottone login...")
        login_btn.click()
        time.sleep(5)
        screenshot(driver, "after_login_click")
        
        log.info("✅ Debug login completato")
        return True
        
    except Exception as e:
        log.error(f"❌ Errore debug: {e}")
        if driver:
            screenshot(driver, "debug_error")
        return False
        
    finally:
        if driver:
            driver.quit()

if __name__ == "__main__":
    debug_login()