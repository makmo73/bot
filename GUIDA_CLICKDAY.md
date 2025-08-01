# 🚀 GUIDA RAPIDA CLICKDAY - Nike Bot

## ⚡ Avvio Veloce

### 1. Preparazione (5 minuti prima)
```bash
# Windows
avvia_clickday.bat

# Oppure manualmente:
nike_bot_env\Scripts\activate
python nike_clickday_bot.py
```

### 2. Login Manuale
1. Il bot si aprirà automaticamente
2. **Fai login manualmente** su Nike (più sicuro)
3. Premi **INVIO** quando sei loggato
4. Il bot verificherà il login e partirà

## 🎯 Configurazione Prodotti

### Modifica Prodotti in `nike_clickday_bot.py`:
```python
PRODUCTS = [
    {
        "url": "https://www.nike.com/it/t/air-jordan-1-...",
        "sizes": ["42", "42.5", "43", "43.5", "44"],
        "max_price": 180.0,
        "name": "AJ1 Chicago",
        "color": None
    }
]
```

### Parametri:
- **url**: Link diretto al prodotto Nike
- **sizes**: Lista taglie preferite (ordine di priorità)
- **max_price**: Prezzo massimo in euro
- **name**: Nome prodotto (per log)
- **color**: Colore specifico (opzionale)

## ⏰ Timing Clickday

### Configura in `.env`:
```env
CLICKDAY_TIME=13:30:00
PRE_LOAD_TIME=300
```

### Orari Tipici:
- **SNKRS**: 13:00:00
- **Nike.com**: 13:30:00
- **Outlet**: 14:00:00

## 🔧 Modalità Test

### Test Rapido (senza attesa):
```bash
python nike_clickday_bot.py --test-mode
```

### Test Completo:
```bash
python test_bot_logged.py
```

### Test Verifica Pre-Clickday:
```bash
python test_verifica_pre_clickday.py
```

## 📱 Notifiche (Opzionale)

### Telegram:
1. Crea bot con @BotFather
2. Configura `TELEGRAM_TOKEN` e `TELEGRAM_CHATID` in `.env`

### Gmail 2FA:
1. Attiva 2FA su Google
2. Genera password app
3. Configura `GMAIL_USER` e `GMAIL_PASS` in `.env`

## 🎯 Strategia Clickday

### 1. Preparazione (30 min prima):
- ✅ Verifica login Nike
- ✅ Testa bot con `--test-mode`
- ✅ Controlla prodotti configurati
- ✅ Verifica notifiche

### 2. Verifica Automatica (30 min prima):
- 🔍 **VERIFICA AUTOMATICA SITO** - Il bot controlla automaticamente:
  - ✅ Homepage Nike
  - ✅ Selettori prezzi
  - ✅ Selettori taglie
  - ✅ Selettori carrello
  - ✅ Rilevamento login
- 📱 Notifiche Telegram sui risultati
- 🛑 Se il sito è cambiato, il bot si ferma e richiede intervento manuale

### 3. Clickday:
- 🚀 Bot parte automaticamente dopo verifica
- ⏰ Attende clickday
- 🎯 Acquisti automatici al clickday
- 📱 Notifiche in tempo reale

### 3. Post-Clickday:
- 📊 Controlla risultati
- 🛒 Verifica carrello
- 💳 Completa acquisto manualmente

## ⚠️ Avvertenze Importanti

### Sicurezza:
- **Non condividere** mai il file `.env`
- **Testa sempre** su prodotti economici
- **Rispetta** i Terms of Service Nike
- **Usa responsabilmente**

### Performance:
- **Connessione stabile** richiesta
- **Chrome aggiornato** necessario
- **CPU libera** per massime prestazioni
- **Non usare VPN** (può rallentare)

## 🆘 Risoluzione Problemi

### Bot non parte:
```bash
# Verifica ambiente
nike_bot_env\Scripts\activate
python -c "import selenium; print('OK')"
```

### Login non rilevato:
1. Fai logout e login manuale
2. Verifica che sia Nike.com/it
3. Controlla screenshot di debug

### Prodotti non trovati:
1. Verifica URL prodotti
2. Controlla se taglie disponibili
3. Aggiorna selettori se necessario

## 🏆 Pronto per il Clickday!

Una volta configurato tutto:
1. **Testa** con `--test-mode`
2. **Verifica** login
3. **Avvia** 5 min prima del clickday
4. **Aspetta** risultati automatici

**Buona fortuna! 🎯** 