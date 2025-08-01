#!/usr/bin/env python3
"""
Nike Bot Interattivo
Bot completamente interattivo per clickday Nike
"""

import os
import sys
import time
import logging
import re
from datetime import datetime, timedelta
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
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s %(levelname)s: %(message)s',
    handlers=[
        logging.FileHandler('nike_bot_interattivo.log'),
        logging.StreamHandler()
    ]
)
log = logging.getLogger(__name__)

class NikeBotInterattivo:
    def __init__(self):
        self.driver = None
        self.wait = None
        self.products = []
        self.clickday_time = None
        
    def setup_driver(self):
        """Inizializza ChromeDriver"""
        try:
            options = Options()
            
            # User data directory fisso per salvare sessione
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
            self.driver = webdriver.Chrome(service=service, options=options)
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            self.driver.implicitly_wait(20)
            self.wait = WebDriverWait(self.driver, 20)
            
            log.info("✅ ChromeDriver inizializzato correttamente")
            log.info(f"📁 Sessione salvata in: {session_dir}")
            return True
            
        except Exception as e:
            log.error(f"❌ Errore inizializzazione ChromeDriver: {e}")
            return False
    
    def take_screenshot(self, reason):
        """Salva screenshot"""
        try:
            ts = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"interactive_{reason}_{ts}.png"
            self.driver.save_screenshot(filename)
            log.info(f"📸 Screenshot: {filename}")
        except Exception as e:
            log.warning(f"❌ Errore screenshot: {e}")
    
    def check_login_status(self):
        """Verifica se l'utente è loggato"""
        try:
            self.driver.get("https://www.nike.com/it")
            time.sleep(5)
            
            # Gestisci banner cookie se presente
            try:
                cookie_button = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Accetta tutti') or contains(text(), 'Accept All')]")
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
                    elements = self.driver.find_elements(By.XPATH, indicator)
                    for element in elements:
                        if element.is_displayed():
                            log.info(f"✅ Utente loggato - trovato: {indicator}")
                            return True
                except:
                    continue
            
            # Controlla URL
            current_url = self.driver.current_url
            if "login" in current_url.lower() or "signin" in current_url.lower():
                log.warning("⚠️ Reindirizzato a pagina login")
                return False
            
            log.warning("⚠️ Utente non loggato")
            return False
            
        except Exception as e:
            log.error(f"❌ Errore verifica login: {e}")
            return False
    
    def fase1_login_manuale(self):
        """Fase 1: Login manuale"""
        log.info("=" * 60)
        log.info("🔐 FASE 1: LOGIN MANUALE")
        log.info("=" * 60)
        
        # Setup browser
        if not self.setup_driver():
            return False
        
        # Verifica se già loggato
        if self.check_login_status():
            log.info("✅ Già loggato! Procedi alla Fase 2")
            return True
        
        # Login manuale richiesto
        log.info("🔐 LOGIN MANUALE RICHIESTO")
        log.info("📋 ISTRUZIONI:")
        log.info("   1. Il browser si aprirà automaticamente")
        log.info("   2. Vai su https://www.nike.com/it")
        log.info("   3. Fai login con le tue credenziali")
        log.info("   4. Assicurati di essere nella homepage Nike")
        log.info("   5. Torna qui e premi INVIO")
        log.info("")
        
        # Apri Nike
        self.driver.get("https://www.nike.com/it")
        self.take_screenshot("login_page")
        
        input("Premi INVIO quando hai fatto login...")
        
        # Verifica login
        if self.check_login_status():
            log.info("✅ Login verificato con successo!")
            self.take_screenshot("login_success")
            return True
        else:
            log.error("❌ Login non verificato")
            self.take_screenshot("login_failed")
            return False
    
    def fase2_configurazione_prodotti(self):
        """Fase 2: Configurazione prodotti"""
        log.info("=" * 60)
        log.info("🛍️ FASE 2: CONFIGURAZIONE PRODOTTI")
        log.info("=" * 60)
        
        self.products = []
        
        while True:
            log.info("📦 CONFIGURAZIONE NUOVO PRODOTTO")
            log.info("")
            
            # URL prodotto
            while True:
                url = input("🔗 Inserisci URL prodotto Nike: ").strip()
                if url.startswith("https://www.nike.com/"):
                    break
                else:
                    log.warning("⚠️ URL non valido. Deve iniziare con https://www.nike.com/")
            
            # Nome prodotto
            name = input("📝 Nome prodotto (per riferimento): ").strip()
            if not name:
                name = f"Prodotto {len(self.products) + 1}"
            
            # Taglie
            log.info("👟 Inserisci taglie (separate da virgola, es: 42, 42.5, 43):")
            sizes_input = input("Taglie: ").strip()
            sizes = [size.strip() for size in sizes_input.split(",") if size.strip()]
            
            if not sizes:
                log.warning("⚠️ Nessuna taglia inserita, uso taglia di default")
                sizes = ["42"]
            
            # Prezzo massimo
            while True:
                try:
                    max_price = float(input("💰 Prezzo massimo (€): ").strip())
                    break
                except ValueError:
                    log.warning("⚠️ Inserisci un numero valido")
            
            # Colore (opzionale)
            color = input("🎨 Colore specifico (opzionale, premi INVIO per saltare): ").strip()
            if not color:
                color = None
            
            # Quantità
            while True:
                try:
                    quantity = int(input("📦 Quantità da acquistare: ").strip())
                    if quantity > 0:
                        break
                    else:
                        log.warning("⚠️ Quantità deve essere maggiore di 0")
                except ValueError:
                    log.warning("⚠️ Inserisci un numero valido")
            
            # Crea prodotto
            product = {
                "url": url,
                "name": name,
                "sizes": sizes,
                "max_price": max_price,
                "color": color,
                "quantity": quantity
            }
            
            self.products.append(product)
            
            log.info(f"✅ Prodotto aggiunto: {name}")
            log.info(f"   URL: {url}")
            log.info(f"   Taglie: {', '.join(sizes)}")
            log.info(f"   Prezzo max: {max_price} €")
            log.info(f"   Quantità: {quantity}")
            if color:
                log.info(f"   Colore: {color}")
            
            # Altro prodotto?
            add_more = input("\n➕ Aggiungere altro prodotto? (s/n): ").strip().lower()
            if add_more not in ['s', 'si', 'y', 'yes']:
                break
        
        log.info(f"✅ Configurati {len(self.products)} prodotti")
        return True
    
    def fase3_timing_clickday(self):
        """Fase 3: Timing clickday"""
        log.info("=" * 60)
        log.info("⏰ FASE 3: TIMING CLICKDAY")
        log.info("=" * 60)
        
        # Orario clickday
        while True:
            time_input = input("🕐 Orario clickday (formato HH:MM, es: 13:30): ").strip()
            try:
                # Verifica formato
                if re.match(r'^([0-1]?[0-9]|2[0-3]):[0-5][0-9]$', time_input):
                    self.clickday_time = datetime.strptime(time_input, "%H:%M").time()
                    break
                else:
                    log.warning("⚠️ Formato non valido. Usa HH:MM (es: 13:30)")
            except ValueError:
                log.warning("⚠️ Orario non valido")
        
        # Verifica se orario è nel futuro
        now = datetime.now().time()
        if self.clickday_time <= now:
            log.warning("⚠️ Orario nel passato! Il clickday partirà domani")
        
        log.info(f"✅ Clickday configurato per le {self.clickday_time.strftime('%H:%M')}")
        
        # Conferma finale
        log.info("=" * 60)
        log.info("📋 RIEPILOGO CONFIGURAZIONE")
        log.info("=" * 60)
        log.info(f"⏰ Orario clickday: {self.clickday_time.strftime('%H:%M')}")
        log.info(f"📦 Prodotti configurati: {len(self.products)}")
        
        for i, product in enumerate(self.products, 1):
            log.info(f"   {i}. {product['name']}")
            log.info(f"      Taglie: {', '.join(product['sizes'])}")
            log.info(f"      Quantità: {product['quantity']}")
            log.info(f"      Prezzo max: {product['max_price']} €")
        
        confirm = input("\n✅ Confermare configurazione? (s/n): ").strip().lower()
        return confirm in ['s', 'si', 'y', 'yes']
    
    def fase4_verifica_preparazione(self):
        """Fase 4: Verifica preparazione"""
        log.info("=" * 60)
        log.info("🔍 FASE 4: VERIFICA PREPARAZIONE")
        log.info("=" * 60)
        
        # Verifica login
        log.info("🔐 Verifica login...")
        if not self.check_login_status():
            log.error("❌ Login non verificato")
            return False
        
        # Test prodotti
        log.info("🛍️ Test prodotti configurati...")
        for i, product in enumerate(self.products):
            log.info(f"   Test prodotto {i+1}: {product['name']}")
            
            try:
                self.driver.get(product['url'])
                time.sleep(3)
                
                # Gestisci cookie
                try:
                    cookie_button = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Accetta tutti') or contains(text(), 'Accept All')]")
                    cookie_button.click()
                    time.sleep(1)
                except:
                    pass
                
                # Verifica prezzo
                price_selectors = [
                    "[data-test='product-price']",
                    ".product-price",
                    ".price",
                    "[data-testid='product-price']"
                ]
                
                price_found = False
                for selector in price_selectors:
                    try:
                        element = self.driver.find_element(By.CSS_SELECTOR, selector)
                        if element.text.strip():
                            log.info(f"      ✅ Prezzo trovato: {element.text.strip()}")
                            price_found = True
                            break
                    except:
                        continue
                
                if not price_found:
                    log.warning(f"      ⚠️ Prezzo non trovato per {product['name']}")
                
                # Verifica taglie
                try:
                    size_container_xpath = "//fieldset[contains(., 'Seleziona la taglia') or contains(., 'Select Size')]"
                    self.wait.until(EC.presence_of_element_located((By.XPATH, size_container_xpath)))
                    log.info(f"      ✅ Selettori taglie OK")
                except:
                    log.warning(f"      ⚠️ Selettori taglie non trovati per {product['name']}")
                
                # Verifica carrello
                cart_selectors = [
                    "//button[contains(.,'Aggiungi al carrello')]",
                    "//button[contains(.,'Add to Cart')]",
                    "//input[@value='Aggiungi al carrello']",
                    "//button[@data-test='add-to-cart']"
                ]
                
                cart_found = False
                for selector in cart_selectors:
                    try:
                        element = self.driver.find_element(By.XPATH, selector)
                        if element.is_displayed():
                            log.info(f"      ✅ Bottone carrello trovato")
                            cart_found = True
                            break
                    except:
                        continue
                
                if not cart_found:
                    log.warning(f"      ⚠️ Bottone carrello non trovato per {product['name']}")
                
            except Exception as e:
                log.error(f"      ❌ Errore test prodotto {product['name']}: {e}")
        
        log.info("✅ Verifica preparazione completata")
        return True
    
    def fase5_attesa_clickday(self):
        """Fase 5: Attesa clickday"""
        log.info("=" * 60)
        log.info("⏰ FASE 5: ATTESA CLICKDAY")
        log.info("=" * 60)
        
        # Calcola tempo di attesa
        now = datetime.now()
        target_datetime = datetime.combine(now.date(), self.clickday_time)
        
        # Se orario è già passato oggi, programma per domani
        if target_datetime <= now:
            target_datetime += timedelta(days=1)
        
        wait_seconds = (target_datetime - now).total_seconds()
        
        log.info(f"🎯 Clickday programmato per: {target_datetime.strftime('%Y-%m-%d %H:%M:%S')}")
        log.info(f"⏳ Tempo di attesa: {int(wait_seconds)} secondi ({int(wait_seconds/60)} minuti)")
        log.info("")
        log.info("💡 Il bot si metterà in pausa. Premi CTRL+C per fermare")
        log.info("")
        
        try:
            time.sleep(wait_seconds)
            log.info("🚀 CLICKDAY INIZIATO!")
            return True
        except KeyboardInterrupt:
            log.info("⏹️ Attesa interrotta dall'utente")
            return False
    
    def fase6_esecuzione_clickday(self):
        """Fase 6: Esecuzione clickday"""
        log.info("=" * 60)
        log.info("🎯 FASE 6: ESECUZIONE CLICKDAY")
        log.info("=" * 60)
        
        success_count = 0
        
        for i, product in enumerate(self.products):
            log.info(f"🛍️ Processo prodotto {i+1}/{len(self.products)}: {product['name']}")
            
            for attempt in range(product['quantity']):
                log.info(f"   Tentativo {attempt+1}/{product['quantity']}")
                
                try:
                    # Carica pagina prodotto
                    self.driver.get(product['url'])
                    time.sleep(3)
                    
                    # Gestisci cookie
                    try:
                        cookie_button = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Accetta tutti') or contains(text(), 'Accept All')]")
                        cookie_button.click()
                        time.sleep(1)
                    except:
                        pass
                    
                    # Verifica prezzo
                    price = self.get_price()
                    if price and price > product['max_price']:
                        log.warning(f"   💰 Prezzo {price} € supera limite {product['max_price']} €")
                        continue
                    
                    # Seleziona taglia
                    if not self.select_size(product['sizes']):
                        log.error(f"   ❌ Impossibile selezionare taglia")
                        continue
                    
                    # Seleziona colore se specificato
                    if product['color']:
                        self.select_color(product['color'])
                    
                    # Aggiungi al carrello
                    if self.add_to_cart():
                        log.info(f"   ✅ {product['name']} aggiunto al carrello!")
                        success_count += 1
                        self.take_screenshot(f"success_{product['name'].replace(' ', '_')}")
                    else:
                        log.error(f"   ❌ Impossibile aggiungere al carrello")
                    
                    time.sleep(2)  # Pausa tra tentativi
                    
                except Exception as e:
                    log.error(f"   ❌ Errore processo prodotto: {e}")
                    continue
        
        log.info(f"🏁 Clickday completato: {success_count} prodotti aggiunti")
        return success_count > 0
    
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
                    price_match = re.search(r'[\d,]+\.?\d*', price_text.replace(',', '.'))
                    if price_match:
                        price = float(price_match.group().replace(',', '.'))
                        log.info(f"   💰 Prezzo: {price} €")
                        return price
                except:
                    continue
            
            log.warning("   💰 Prezzo non trovato")
            return None
            
        except Exception as e:
            log.error(f"   ❌ Errore parsing prezzo: {e}")
            return None
    
    def select_size(self, sizes):
        """Seleziona taglia disponibile"""
        try:
            # Attendi che il contenitore delle taglie sia visibile
            size_container_xpath = "//fieldset[contains(., 'Seleziona la taglia') or contains(., 'Select Size')]"
            self.wait.until(EC.presence_of_element_located((By.XPATH, size_container_xpath)))
            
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
                        elements = self.driver.find_elements(by, selector_str)
                        
                        if elements and elements[0].is_displayed():
                            element_to_click = elements[0]
                            
                            input_id = element_to_click.get_attribute('for')
                            if input_id:
                                try:
                                    associated_input = self.driver.find_element(By.ID, input_id)
                                    if not associated_input.is_enabled():
                                        log.warning(f"   👟 Taglia {size} trovata ma disabilitata")
                                        continue
                                except:
                                    pass
                            
                            self.driver.execute_script("arguments[0].scrollIntoView(true);", element_to_click)
                            time.sleep(0.5)
                            self.driver.execute_script("arguments[0].click();", element_to_click)
                            
                            log.info(f"   👟 Taglia {size} selezionata")
                            return True
                    except Exception as e:
                        continue
            
            log.warning("   ❌ Nessuna taglia disponibile trovata")
            return False
            
        except Exception as e:
            log.error(f"   ❌ Errore selezione taglia: {e}")
            return False
    
    def select_color(self, color):
        """Seleziona colore se specificato"""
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
                        log.info(f"   🎨 Colore {color} selezionato")
                        return True
                except:
                    continue
            
            log.warning(f"   🎨 Colore {color} non trovato")
            return False
            
        except Exception as e:
            log.error(f"   ❌ Errore selezione colore: {e}")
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
                                    log.info("   ✅ Prodotto aggiunto al carrello con successo!")
                                    return True
                            except:
                                continue
                        
                        log.info("   ✅ Click su aggiungi al carrello effettuato")
                        return True
                except:
                    continue
            
            log.error("   ❌ Bottone carrello non trovato o non cliccabile")
            return False
            
        except Exception as e:
            log.error(f"   ❌ Errore aggiunta al carrello: {e}")
            return False
    
    def run(self):
        """Esegue il bot interattivo completo"""
        try:
            log.info("🤖 NIKE BOT INTERATTIVO")
            log.info("=" * 60)
            log.info("Questo bot ti guiderà step-by-step attraverso:")
            log.info("1. Login manuale")
            log.info("2. Configurazione prodotti")
            log.info("3. Timing clickday")
            log.info("4. Verifica preparazione")
            log.info("5. Attesa clickday")
            log.info("6. Esecuzione clickday")
            log.info("=" * 60)
            
            # Fase 1: Login manuale
            if not self.fase1_login_manuale():
                log.error("❌ Fase 1 fallita")
                return False
            
            # Fase 2: Configurazione prodotti
            if not self.fase2_configurazione_prodotti():
                log.error("❌ Fase 2 fallita")
                return False
            
            # Fase 3: Timing clickday
            if not self.fase3_timing_clickday():
                log.error("❌ Fase 3 fallita")
                return False
            
            # Fase 4: Verifica preparazione
            if not self.fase4_verifica_preparazione():
                log.error("❌ Fase 4 fallita")
                return False
            
            # Fase 5: Attesa clickday
            if not self.fase5_attesa_clickday():
                log.error("❌ Fase 5 fallita")
                return False
            
            # Fase 6: Esecuzione clickday
            success = self.fase6_esecuzione_clickday()
            
            if success:
                log.info("🎉 BOT COMPLETATO CON SUCCESSO!")
            else:
                log.warning("⚠️ Bot completato con alcuni problemi")
            
            return success
            
        except Exception as e:
            log.error(f"❌ Errore fatale: {e}")
            return False
        
        finally:
            if self.driver:
                self.driver.quit()

def main():
    """Funzione principale"""
    bot = NikeBotInterattivo()
    success = bot.run()
    
    if success:
        log.info("✅ Bot terminato con successo")
    else:
        log.error("❌ Bot terminato con errori")
    
    return success

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1) 