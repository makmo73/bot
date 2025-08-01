#!/usr/bin/env python3
"""
🔧 Utilità Debug e Monitoraggio
Script per diagnosticare problemi e monitorare il bot
"""

import os
import sys
import json
import time
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

def debug_page_elements(driver, url):
    """Debug elementi pagina prodotto Nike"""
    print(f"Debug elementi su: {url}")
    
    driver.get(url)
    time.sleep(5)
    
    # Analizza elementi comuni
    elements_to_check = {
        "Prezzo": [
            "[data-test='product-price']",
            ".product-price", 
            ".price",
            "//span[contains(@class, 'price')]"
        ],
        "Taglie": [
            "//input[@type='radio' and contains(@data-attr, '42')]",
            "//button[contains(@data-testid, 'size')]",
            ".size-selector"
        ],
        "Bottone Carrello": [
            "//button[contains(., 'Aggiungi al carrello')]",
            "[data-test='add-to-cart']",
            "//button[contains(@data-testid, 'add-to-cart')]"
        ],
        "Waiting Room": [
            ".waiting-room-container",
            "[data-test='waiting-room']",
            ".nike-waiting-room-overlay"
        ]
    }
    
    results = {}
    
    for category, selectors in elements_to_check.items():
        results[category] = []
        print(f"\n {category}:")
        
        for selector in selectors:
            try:
                if selector.startswith("//"):
                    elements = driver.find_elements(By.XPATH, selector)
                else:
                    elements = driver.find_elements(By.CSS_SELECTOR, selector)
                
                if elements:
                    element = elements[0]
                    text = element.text.strip()[:50] if element.text else ""
                    enabled = element.is_enabled() if hasattr(element, 'is_enabled') else "N/A"
                    
                    result = {
                        "selector": selector,
                        "found": True,
                        "count": len(elements),
                        "text": text,
                        "enabled": enabled
                    }
                    
                    print(f"   {selector} -> {len(elements)} elementi -> '{text}' (abilitato: {enabled})")
                else:
                    result = {
                        "selector": selector,
                        "found": False,
                        "count": 0
                    }
                    print(f"   {selector} -> non trovato")
                
                results[category].append(result)
                
            except Exception as e:
                result = {
                    "selector": selector,
                    "found": False,
                    "error": str(e)
                }
                results[category].append(result)
                print(f"   {selector} -> errore: {e}")
    
    # Salva report
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"debug_report_{timestamp}.json"
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump({
            "url": url,
            "timestamp": timestamp,
            "results": results
        }, f, indent=2, ensure_ascii=False)
    
    print(f"
 Report salvato: {filename}")
    return results

def monitor_page_changes(driver, url, duration_minutes=10):
    """Monitora cambiamenti nella pagina"""
    print(f" Monitoraggio pagina per {duration_minutes} minuti...")
    
    driver.get(url)
    
    end_time = time.time() + (duration_minutes * 60)
    check_interval = 30  # secondi
    
    previous_elements = {}
    changes_detected = []
    
    while time.time() < end_time:
        current_time = datetime.now().strftime('%H:%M:%S')
        print(f"\n🕐 Check {current_time}")
        
        # Controlla elementi chiave
        current_elements = {}
        
        # Prezzo
        try:
            price_el = driver.find_element(By.CSS_SELECTOR, "[data-test='product-price'], .product-price, .price")
            current_elements['price'] = price_el.text.strip()
        except:
            current_elements['price'] = "NON_TROVATO"
        
        # Bottone carrello
        try:
            cart_btn = driver.find_element(By.XPATH, "//button[contains(., 'Aggiungi al carrello')]")
            current_elements['cart_enabled'] = cart_btn.is_enabled()
        except:
            current_elements['cart_enabled'] = False
        
        # Taglie disponibili
        try:
            size_elements = driver.find_elements(By.XPATH, "//input[@type='radio' and not(@disabled)]")
            current_elements['available_sizes'] = len(size_elements)
        except:
            current_elements['available_sizes'] = 0
        
        # Rileva cambiamenti
        if previous_elements:
            for key, current_value in current_elements.items():
                previous_value = previous_elements.get(key)
                if previous_value != current_value:
                    change = {
                        "time": current_time,
                        "element": key,
                        "from": previous_value,
                        "to": current_value
                    }
                    changes_detected.append(change)
                    print(f"  🔄 {key}: {previous_value} → {current_value}")
        
        previous_elements = current_elements.copy()
        
        print(f"  💰 Prezzo: {current_elements['price']}")
        print(f"  🛒 Carrello: {'✅' if current_elements['cart_enabled'] else '❌'}")
        print(f"  👟 Taglie: {current_elements['available_sizes']}")
        
        if time.time() < end_time:
            time.sleep(check_interval)
    
    # Salva log cambiamenti
    if changes_detected:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"changes_log_{timestamp}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump({
                "url": url,
                "monitoring_duration": duration_minutes,
                "changes": changes_detected
            }, f, indent=2, ensure_ascii=False)
        
        print(f"\n📊 {len(changes_detected)} cambiamenti rilevati → {filename}")
    else:
        print("\n✅ Nessun cambiamento rilevato")

def test_selectors_performance(driver, url):
    """Testa performance dei selettori"""
    print(f"⚡ Test performance selettori su: {url}")
    
    driver.get(url)
    time.sleep(3)
    
    selectors_to_test = [
        ("Prezzo CSS", "[data-test='product-price']"),
        ("Prezzo Classe", ".product-price"),
        ("Prezzo XPath", "//span[contains(@class, 'price')]"),
        ("Taglia Radio", "//input[@type='radio' and contains(@data-attr, '42')]"),
        ("Bottone Carrello", "//button[contains(., 'Aggiungi al carrello')]")
    ]
    
    performance_results = []
    
    for name, selector in selectors_to_test:
        times = []
        
        # Test 5 volte
        for i in range(5):
            start_time = time.time()
            
            try:
                if selector.startswith("//"):
                    elements = driver.find_elements(By.XPATH, selector)
                else:
                    elements = driver.find_elements(By.CSS_SELECTOR, selector)
                
                end_time = time.time()
                elapsed = (end_time - start_time) * 1000  # millisecondi
                times.append(elapsed)
                found = len(elements) > 0
                
            except Exception as e:
                elapsed = -1
                found = False
        
        if times and all(t >= 0 for t in times):
            avg_time = sum(times) / len(times)
            min_time = min(times)
            max_time = max(times)
            
            performance_results.append({
                "name": name,
                "selector": selector,
                "found": found,
                "avg_ms": round(avg_time, 2),
                "min_ms": round(min_time, 2),
                "max_ms": round(max_time, 2)
            })
            
            print(f"  {name}: {avg_time:.1f}ms avg ({'✅' if found else '❌'})")
        else:
            print(f"  {name}: ERRORE")
    
    # Trova selettore più veloce per categoria
    if performance_results:
        fastest = min(performance_results, key=lambda x: x['avg_ms'] if x['found'] else 999999)
        print(f"\n🏁 Selettore più veloce: {fastest['name']} ({fastest['avg_ms']}ms)")

def main():
    """Menu principale utilità"""
    if len(sys.argv) < 2:
        print("🔧 Utilità Debug Nike Bot")
        print("\nUso:")
        print("  python debug_utils.py debug <URL>          # Debug elementi pagina")
        print("  python debug_utils.py monitor <URL> [MIN]  # Monitora cambiamenti")
        print("  python debug_utils.py performance <URL>    # Test performance")
        print("\nEsempio:")
        print("  python debug_utils.py debug https://www.nike.com/it/t/product/...")
        return
    
    command = sys.argv[1]
    
    if len(sys.argv) < 3:
        print("❌ URL richiesto")
        return
    
    url = sys.argv[2]
    
    # Setup Chrome
    options = Options()
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    
    try:
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
        driver.implicitly_wait(10)
        
        if command == "debug":
            debug_page_elements(driver, url)
        elif command == "monitor":
            duration = int(sys.argv[3]) if len(sys.argv) > 3 else 10
            monitor_page_changes(driver, url, duration)
        elif command == "performance":
            test_selectors_performance(driver, url)
        else:
            print(f"❌ Comando sconosciuto: {command}")
        
    except Exception as e:
        print(f"❌ Errore: {e}")
    finally:
        if 'driver' in locals():
            driver.quit()

if __name__ == "__main__":
    main()