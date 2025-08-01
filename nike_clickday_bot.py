#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🤖 Bot Nike Clickday - Automazione Completa
Bot professionale per automatizzare acquisti Nike durante i clickday
MODELLO: Già loggato - focus su acquisti automatici
"""

import os, sys, time, logging, imaplib, email, re, requests, tempfile
from datetime import datetime, timedelta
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

# ====== CONFIGURAZIONE ======
PRODUCTS = [
    # ESEMPIO: Air Jordan 1 Chicago
    {
        "url": "https://www.nike.com/it/t/air-jordan-1-retro-high-og-shoes-Pz6fZ9/DZ5485-612",
        "sizes": ["42", "42.5", "43", "43.5", "44"],
        "max_price": 180.0,
        "name": "Air Jordan 1 Chicago",
        "color": None
    },
    # ESEMPIO: Nike Dunk Low Panda
    {
        "url": "https://www.nike.com/it/t/dunk-low-shoes-PZqX9Q/DV0831-100",
        "sizes": ["42", "42.5", "43", "43.5", "44"],
        "max_price": 120.0,
        "name": "Nike Dunk Low Panda",
        "color": None
    },
    # PRODOTTO TEST (economico)
    {
        "url": "https://www.nike.com/it/t/calze-da-training-everyday-lightweight-di-media-lunghezza-nprtVC/SX7676-010",
        "sizes": ["42-46", "38-42", "L"],
        "max_price": 25.0,
        "name": "Nike Socks Test",
        "color": None
    }
]

# Variabili da .env
NIKE_EMAIL = os.getenv('NIKE_EMAIL')
NIKE_PASS = os.getenv('NIKE_PASS')
GMAIL_USER = os.getenv('GMAIL_USER')
GMAIL_PASS = os.getenv('GMAIL_PASS')
TELEGRAM_TOKEN = os.getenv('TELEGRAM_TOKEN')
TELEGRAM_CHATID = os.getenv('TELEGRAM_CHATID')
CLICKDAY_TIME = os.getenv('CLICKDAY_TIME', '13:30:00')
PRE_LOAD_TIME = int(os.getenv('PRE_LOAD_TIME', 300))
MAX_RETRIES = int(os.getenv('MAX_RETRIES', 15))
RETRY_DELAY = int(os.getenv('RETRY_DELAY', 3))
HEADLESS_MODE = os.getenv('HEADLESS_MODE', 'False').lower() == 'true'
IMPLICIT_WAIT = int(os.getenv('IMPLICIT_WAIT', 10))
PAGE_LOAD_TIMEOUT = int(os.getenv('PAGE_LOAD_TIMEOUT', 30))

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s %(levelname)s: %(message)s',
    handlers=[
        logging.FileHandler('nike_clickday.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
log = logging.getLogger(__name__)

class NikeClickdayBot:
    def __init__(self):
        self.driver = None
        self.wait = None
        
    def setup_driver(self):
        """Inizializza ChromeDriver"""
        try:
            options = Options()
            if HEADLESS_MODE:
                options.add_argument('--headless')
                options.add_argument('--disable-gpu')
                options.add_argument('--window-size=1920,1080')
            
            # User data directory fisso per salvare sessione
            import os
            session_dir = os.path.join(os.getcwd(), "nike_session")
            if not os.path.exists(session_dir):
                os.makedirs(session_dir)
            
            options.add_argument(f'--user-data-dir={session_dir}')
            options.add_argument('--profile-directory=Default')
            
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--disable-blink-features=AutomationControlled')
            options.add_argument('--disable-extensions')
            options.add_argument('--disable-popup-blocking')
            options.add_argument('--disable-background-timer-throttling')
            options.add_argument('--disable-backgrounding-occluded-windows')
            options.add_argument('--disable-renderer-backgrounding')
            options.add_experimental_option("excludeSwitches", ["enable-automation"])
            options.add_experimental_option('useAutomationExtension', False)
            
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=options)
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            self.driver.implicitly_wait(IMPLICIT_WAIT)
            self.driver.set_page_load_timeout(PAGE_LOAD_TIMEOUT)
            self.wait = WebDriverWait(self.driver, IMPLICIT_WAIT)
            
            log.info("✅ ChromeDriver inizializzato correttamente")
            log.info(f"📁 Sessione salvata in: {session_dir}")
        except Exception as e:
            log.error(f"❌ Errore inizializzazione ChromeDriver: {e}")
            raise

    def send_telegram(self, message):
        """Invia notifica Telegram"""
        if not TELEGRAM_TOKEN or not TELEGRAM_CHATID:
            return
        try:
            url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
            data = {"chat_id": TELEGRAM_CHATID, "text": message}
            requests.post(url, data=data, timeout=5)
        except Exception as e:
            log.warning(f"❌ Errore Telegram: {e}")

    def take_screenshot(self, reason="step"):
        """Salva screenshot"""
        try:
            ts = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{reason}_{ts}.png"
            self.driver.save_screenshot(filename)
            log.info(f"📸 Screenshot salvato: {filename}")
        except Exception as e:
            log.warning(f"❌ Errore screenshot: {e}")

    def check_login_status(self):
        """Verifica se l'utente è già loggato"""
        try:
            # Vai alla homepage Nike
            self.driver.get("https://www.nike.com/it")
            time.sleep(5)  # Più tempo per caricare
            
            # Gestisci banner cookie se presente
            try:
                cookie_button = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Accetta tutti') or contains(text(), 'Accept All')]")
                cookie_button.click()
                time.sleep(2)
            except:
                pass
            
            # Cerca indicatori di login più specifici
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
                    elements = self.driver.find_elements(By.XPATH, indicator)
                    for element in elements:
                        if element.is_displayed():
                            log.info(f"✅ Utente già loggato - trovato: {indicator}")
                            return True
                except:
                    continue
            
            # Controlla anche se siamo reindirizzati a una pagina di login
            current_url = self.driver.current_url
            if "login" in current_url.lower() or "signin" in current_url.lower():
                log.warning("⚠️ Reindirizzato a pagina login - sessione scaduta")
                self.take_screenshot("redirected_to_login")
                return False
            
            log.warning("⚠️ Utente non loggato - fai login manualmente")
            self.take_screenshot("not_logged_in")
            return False
            
        except Exception as e:
            log.error(f"❌ Errore verifica login: {e}")
            self.take_screenshot("login_check_error")
            return False

    def wait_for_manual_login(self):
        """Attende che l'utente faccia login manualmente"""
        log.info("🔐 ATTENZIONE: Fai login manualmente su Nike")
        log.info("📋 Istruzioni:")
        log.info("   1. Vai su https://www.nike.com/it")
        log.info("   2. Fai login con le tue credenziali")
        log.info("   3. Torna qui e premi INVIO")
        
        self.send_telegram("🔐 Fai login manualmente su Nike, poi premi INVIO")
        
        input("Premi INVIO quando hai fatto login...")
        
        # Verifica login
        if self.check_login_status():
            log.info("✅ Login verificato, procedo con acquisti")
            self.send_telegram("✅ Login verificato, bot pronto per clickday")
            return True
        else:
            log.error("❌ Login non verificato")
            return False

    def get_price(self):
        """Recupera prezzo prodotto"""
        try:
            price_selectors = [
                "[data-test='product-price']",
                ".product-price",
                ".price",
                "[data-testid='product-price']"
            ]
            
            for selector in price_selectors:
                try:
                    element = self.driver.find_element(By.CSS_SELECTOR, selector)
                    price_text = element.text.strip()
                    # Estrai solo numeri e virgola/punto
                    price_match = re.search(r'[\d,]+\.?\d*', price_text.replace(',', '.'))
                    if price_match:
                        price = float(price_match.group().replace(',', '.'))
                        log.info(f"💰 Prezzo trovato: {price} €")
                        return price
                except:
                    continue
            
            log.warning("💰 Prezzo non trovato")
            self.take_screenshot("price_not_found")
            return None
            
        except Exception as e:
            log.error(f"❌ Errore parsing prezzo: {e}")
            return None

    def select_size(self, sizes):
        """Seleziona taglia disponibile"""
        try:
            # Attendi che il contenitore delle taglie sia visibile
            size_container_xpath = "//fieldset[contains(., 'Seleziona la taglia') or contains(., 'Select Size')]"
            self.wait.until(EC.presence_of_element_located((By.XPATH, size_container_xpath)))
            log.info("✅ Contenitore taglie trovato")

            for size in sizes:
                size_selector_format = str(size).replace('.', '-')
                
                selectors_to_try = [
                    (By.CSS_SELECTOR, f"label[for='skuAndSize-{size_selector_format}']"),
                    (By.XPATH, f"//label[contains(., 'EU {size}') and not(contains(@class, 'disabled'))]"),
                    (By.XPATH, f"//label[@aria-label='EU {size}' and not(contains(@class, 'disabled'))]"),
                    (By.XPATH, f"//label[contains(text(), '{size}') and not(contains(@class, 'disabled'))]")
                ]

                for by, selector_str in selectors_to_try:
                    try:
                        log.info(f"🔍 Tentativo selezione taglia {size} con selettore: {selector_str}")
                        elements = self.driver.find_elements(by, selector_str)
                        
                        if elements and elements[0].is_displayed():
                            element_to_click = elements[0]
                            
                            # Verifica se l'input associato è abilitato
                            input_id = element_to_click.get_attribute('for')
                            if input_id:
                                try:
                                    associated_input = self.driver.find_element(By.ID, input_id)
                                    if not associated_input.is_enabled():
                                        log.warning(f"👟 Taglia {size} trovata ma disabilitata.")
                                        continue
                                except:
                                    pass

                            # Scroll e click
                            self.driver.execute_script("arguments[0].scrollIntoView(true);", element_to_click)
                            time.sleep(0.5)
                            self.driver.execute_script("arguments[0].click();", element_to_click)
                            
                            log.info(f"👟 Taglia {size} selezionata con successo!")
                            return True
                    except Exception as e:
                        continue

            log.warning("❌ Nessuna taglia disponibile trovata")
            self.take_screenshot("sizes_not_found")
            return False
            
        except Exception as e:
            log.error(f"❌ Errore selezione taglia: {e}")
            return False

    def select_color(self, color=None):
        """Seleziona colore se specificato"""
        if not color:
            return True
            
        try:
            color_selectors = [
                f"//button[contains(@aria-label, '{color}')]",
                f"//img[contains(@alt, '{color}')]",
                f"//div[contains(@title, '{color}')]"
            ]
            
            for selector in color_selectors:
                try:
                    element = self.driver.find_element(By.XPATH, selector)
                    if element.is_displayed():
                        element.click()
                        log.info(f"🎨 Colore {color} selezionato")
                        return True
                except:
                    continue
            
            log.warning(f"🎨 Colore {color} non trovato")
            return False
            
        except Exception as e:
            log.error(f"❌ Errore selezione colore: {e}")
            return False

    def add_to_cart(self):
        """Aggiunge prodotto al carrello"""
        try:
            cart_selectors = [
                "//button[contains(.,'Aggiungi al carrello')]",
                "//button[contains(.,'Add to Cart')]",
                "//input[@value='Aggiungi al carrello']",
                "//button[@data-test='add-to-cart']"
            ]
            
            for selector in cart_selectors:
                try:
                    element = self.driver.find_element(By.XPATH, selector)
                    if element.is_enabled():
                        log.info(f"🛒 Bottone carrello trovato: {selector}")
                        element.click()
                        time.sleep(3)
                        
                        # Verifica aggiunta al carrello
                        success_indicators = [
                            "//div[contains(text(), 'Aggiunto al carrello')]",
                            "//div[contains(text(), 'Added to Cart')]",
                            "//span[contains(text(), '1')]//ancestor::a[contains(@href, 'cart')]"
                        ]
                        
                        for indicator in success_indicators:
                            try:
                                success_element = self.driver.find_element(By.XPATH, indicator)
                                if success_element.is_displayed():
                                    log.info("✅ Prodotto aggiunto al carrello con successo!")
                                    return True
                            except:
                                continue
                        
                        log.info("✅ Click su aggiungi al carrello effettuato")
                        return True
                except:
                    continue
            
            log.error("❌ Bottone carrello non trovato o non cliccabile")
            self.take_screenshot("cart_button_not_found")
            return False
            
        except Exception as e:
            log.error(f"❌ Errore aggiunta al carrello: {e}")
            return False

    def process_product(self, product):
        """Processa singolo prodotto"""
        try:
            log.info(f"🛍️ Processo prodotto: {product['name']}")
            log.info(f"🔗 URL: {product['url']}")
            
            self.driver.get(product["url"])
            time.sleep(3)

            # Gestisci banner cookie
            try:
                cookie_button = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Accetta tutti') or contains(text(), 'Accept All')]")
                cookie_button.click()
                log.info("🍪 Banner cookie gestito")
                time.sleep(1)
            except:
                log.info("🍪 Nessun banner cookie trovato o già accettato.")

            # Verifica prezzo
            price = self.get_price()
            if price and price > product["max_price"]:
                log.warning(f"💰 Prezzo {price} € supera il limite di {product['max_price']} €")
                return False

            # Seleziona taglia
            if not self.select_size(product["sizes"]):
                log.error("❌ Impossibile selezionare taglia")
                return False

            # Seleziona colore se specificato
            if not self.select_color(product.get("color")):
                log.warning("⚠️ Impossibile selezionare colore, continuo comunque")

            # Aggiungi al carrello
            if not self.add_to_cart():
                log.error("❌ Impossibile aggiungere al carrello")
                return False

            log.info(f"✅ Prodotto {product['name']} processato con successo!")
            self.send_telegram(f"✅ {product['name']} aggiunto al carrello!")
            return True

        except Exception as e:
            log.error(f"❌ Errore processo prodotto {product['name']}: {e}")
            self.take_screenshot(f"error_{product['name'].replace(' ', '_')}")
            return False

    def wait_for_clickday(self):
        """Attende l'orario del clickday"""
        target_time = datetime.strptime(CLICKDAY_TIME, "%H:%M:%S").time()
        now = datetime.now().time()
        
        if now < target_time:
            wait_seconds = (datetime.combine(datetime.today(), target_time) - 
                          datetime.combine(datetime.today(), now)).seconds
            log.info(f"⏰ Attendo clickday alle {CLICKDAY_TIME} ({wait_seconds} secondi)")
            self.send_telegram(f"⏰ Bot in attesa clickday {CLICKDAY_TIME}")
            time.sleep(wait_seconds)
        
        log.info("🚀 Clickday iniziato!")

    def verify_site_integrity(self):
        """Verifica integrità del sito Nike 30 min prima del clickday"""
        log.info("🔍 VERIFICA INTEGRITÀ SITO NIKE - 30 min prima del clickday")
        self.send_telegram("🔍 Verifica integrità sito Nike in corso...")
        
        verification_results = {
            "homepage": False,
            "product_page": False,
            "price_selectors": False,
            "size_selectors": False,
            "cart_selectors": False,
            "login_detection": False
        }
        
        try:
            # Test 1: Homepage Nike
            log.info("📄 Test homepage Nike...")
            self.driver.get("https://www.nike.com/it")
            time.sleep(3)
            
            # Verifica elementi homepage
            homepage_indicators = [
                "//a[contains(@href, 'member')]",
                "//a[contains(@href, 'profile')]",
                "//button[contains(text(), 'Account')]",
                "//a[contains(text(), 'Account')]"
            ]
            
            for indicator in homepage_indicators:
                try:
                    element = self.driver.find_element(By.XPATH, indicator)
                    if element.is_displayed():
                        verification_results["homepage"] = True
                        log.info("✅ Homepage Nike OK")
                        break
                except:
                    continue
            
            if not verification_results["homepage"]:
                log.warning("⚠️ Homepage Nike potrebbe essere cambiata")
            
            # Test 2: Pagina prodotto di test
            log.info("🛍️ Test pagina prodotto...")
            test_product = {
                "url": "https://www.nike.com/it/t/calze-da-training-everyday-lightweight-di-media-lunghezza-nprtVC/SX7676-010",
                "name": "Calze Test"
            }
            
            self.driver.get(test_product["url"])
            time.sleep(3)
            
            # Gestisci cookie
            try:
                cookie_button = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Accetta tutti') or contains(text(), 'Accept All')]")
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
                    element = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if element.text.strip():
                        verification_results["price_selectors"] = True
                        log.info(f"✅ Selettore prezzi OK: {selector}")
                        break
                except:
                    continue
            
            # Test 4: Selettori taglie
            log.info("👟 Test selettori taglie...")
            try:
                size_container_xpath = "//fieldset[contains(., 'Seleziona la taglia') or contains(., 'Select Size')]"
                self.wait.until(EC.presence_of_element_located((By.XPATH, size_container_xpath)))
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
                    element = self.driver.find_element(By.XPATH, selector)
                    if element.is_displayed():
                        verification_results["cart_selectors"] = True
                        log.info(f"✅ Selettore carrello OK: {selector}")
                        break
                except:
                    continue
            
            # Test 6: Rilevamento login
            log.info("🔐 Test rilevamento login...")
            self.driver.get("https://www.nike.com/it")
            time.sleep(2)
            
            login_indicators = [
                "//a[contains(@href, 'member')]",
                "//a[contains(@href, 'profile')]",
                "//button[contains(text(), 'Account')]",
                "//a[contains(text(), 'Account')]"
            ]
            
            for indicator in login_indicators:
                try:
                    element = self.driver.find_element(By.XPATH, indicator)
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
                log.info("🎉 SITO VERIFICATO - Bot pronto per clickday!")
                self.send_telegram(f"🎉 Verifica sito completata: {success_count}/{total_tests} OK")
                self.take_screenshot("site_verification_success")
                return True
            else:
                log.error("❌ SITO MODIFICATO - Verifica manuale richiesta!")
                self.send_telegram(f"❌ ATTENZIONE: Sito modificato! {success_count}/{total_tests} test falliti")
                self.take_screenshot("site_verification_failed")
                return False
                
        except Exception as e:
            log.error(f"❌ Errore verifica integrità sito: {e}")
            self.send_telegram(f"❌ Errore verifica sito: {e}")
            self.take_screenshot("site_verification_error")
            return False

    def pre_clickday_verification(self):
        """Verifica completa 30 min prima del clickday"""
        log.info("🚀 VERIFICA PRE-CLICKDAY - 30 minuti prima")
        self.send_telegram("🚀 Avvio verifica pre-clickday")
        
        # Setup driver se non già fatto
        if not self.driver:
            self.setup_driver()
        
        # Verifica 1: Login
        log.info("🔐 Verifica login...")
        if not self.check_login_status():
            log.error("❌ Login non verificato - fai login manualmente")
            self.send_telegram("❌ Login non verificato - intervento manuale richiesto")
            if not self.wait_for_manual_login():
                return False
        
        # Verifica 2: Integrità sito
        log.info("🔍 Verifica integrità sito...")
        if not self.verify_site_integrity():
            log.error("❌ Sito modificato - verifica manuale richiesta")
            self.send_telegram("❌ Sito Nike modificato - verifica manuale richiesta")
            return False
        
        # Verifica 3: Prodotti configurati
        log.info("📦 Verifica prodotti configurati...")
        for i, product in enumerate(PRODUCTS):
            log.info(f"   Prodotto {i+1}: {product['name']}")
            log.info(f"   URL: {product['url']}")
            log.info(f"   Taglie: {', '.join(product['sizes'])}")
            log.info(f"   Prezzo max: {product['max_price']} €")
        
        # Verifica 4: Connessione
        log.info("🌐 Verifica connessione...")
        try:
            response = requests.get("https://www.nike.com/it", timeout=10)
            if response.status_code == 200:
                log.info("✅ Connessione Nike OK")
            else:
                log.warning(f"⚠️ Connessione Nike: {response.status_code}")
        except Exception as e:
            log.error(f"❌ Errore connessione: {e}")
        
        log.info("=" * 60)
        log.info("✅ VERIFICA PRE-CLICKDAY COMPLETATA")
        log.info("🎯 Bot pronto per clickday!")
        log.info("=" * 60)
        
        self.send_telegram("✅ Verifica pre-clickday completata - Bot pronto!")
        return True

    def run(self):
        """Esegue il bot principale"""
        try:
            log.info("🤖 Avvio Nike Clickday Bot (Modalità: Già Loggato)")
            self.send_telegram("🤖 Bot Nike avviato - Modalità già loggato")
            
            self.setup_driver()
            
            # Verifica login o attendi login manuale
            if not self.check_login_status():
                if not self.wait_for_manual_login():
                    log.error("❌ Login fallito")
                    return False
            
            # Attendi clickday se necessario
            if '--no-wait' not in sys.argv:
                # Calcola tempo per verifica pre-clickday (30 min prima)
                target_time = datetime.strptime(CLICKDAY_TIME, "%H:%M:%S").time()
                verification_time = (datetime.combine(datetime.today(), target_time) - timedelta(minutes=30)).time()
                now = datetime.now().time()
                
                if now < verification_time:
                    # Attendi verifica pre-clickday
                    wait_seconds = (datetime.combine(datetime.today(), verification_time) - 
                                  datetime.combine(datetime.today(), now)).seconds
                    log.info(f"⏰ Attendo verifica pre-clickday alle {verification_time.strftime('%H:%M:%S')} ({wait_seconds} secondi)")
                    self.send_telegram(f"⏰ Bot in attesa verifica pre-clickday {verification_time.strftime('%H:%M:%S')}")
                    time.sleep(wait_seconds)
                
                # Esegui verifica pre-clickday
                log.info("🔍 Avvio verifica pre-clickday (30 min prima)")
                if not self.pre_clickday_verification():
                    log.error("❌ Verifica pre-clickday fallita")
                    self.send_telegram("❌ Verifica pre-clickday fallita - intervento manuale richiesto")
                    return False
                
                # Attendi clickday
                self.wait_for_clickday()
            
            # Processa prodotti
            success_count = 0
            for i, product in enumerate(PRODUCTS):
                log.info(f"📦 Prodotto {i+1}/{len(PRODUCTS)}")
                
                for attempt in range(MAX_RETRIES):
                    if self.process_product(product):
                        success_count += 1
                        break
                    else:
                        log.warning(f"❌ Tentativo {attempt+1}/{MAX_RETRIES} fallito")
                        if attempt < MAX_RETRIES - 1:
                            time.sleep(RETRY_DELAY)
                            self.driver.refresh()
                            time.sleep(2)
                
                log.info("=" * 50)
            
            log.info(f"🏁 Bot completato: {success_count}/{len(PRODUCTS)} prodotti acquistati")
            self.send_telegram(f"🏁 Bot completato: {success_count}/{len(PRODUCTS)} prodotti")
            
            return success_count > 0
            
        except Exception as e:
            log.error(f"❌ Errore fatale: {e}")
            self.take_screenshot("fatal_error")
            self.send_telegram(f"❌ Errore fatale bot: {e}")
            return False
            
        finally:
            if self.driver:
                self.driver.quit()

def main():
    """Funzione principale"""
    bot = NikeClickdayBot()
    
    if '--test-mode' in sys.argv:
        log.info("🧪 Modalità test attivata")
        # Test senza attesa clickday
        sys.argv.append('--no-wait')
    
    success = bot.run()
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)