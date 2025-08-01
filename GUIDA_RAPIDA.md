# 🚀 GUIDA RAPIDA - Nike Clickday Bot

**Setup automatico in 5 minuti!**

## ⚡ Installazione Veloce

### 1. Download e Setup
```bash
# Scarica tutti i file in una cartella
# Apri terminale nella cartella

# Setup automatico (Windows/Mac/Linux)
python setup.py
```

### 2. Attiva Ambiente
```bash
# Windows
nike_bot_env\Scripts\activate

# Mac/Linux  
source nike_bot_env/bin/activate
```

### 3. Configura Credenziali
Modifica il file `.env`:

```env
# Nike Account
NIKE_EMAIL=tuo_email@nike.com
NIKE_PASS=la_tua_password

# Gmail per 2FA (password app da Google)
GMAIL_USER=tuo_gmail@gmail.com
GMAIL_PASS=abcd efgh ijkl mnop

# Telegram (opzionale)
TELEGRAM_TOKEN=123456789:ABC...
TELEGRAM_CHATID=123456789

# Timing Clickday
CLICKDAY_TIME=13:30:00
```

### 4. Test Configurazione
```bash
python test_gmail.py      # Test Gmail 2FA
python test_telegram.py   # Test notifiche
python test_bot.py        # Test bot completo
```

### 5. Configura Prodotti
Modifica `nike_clickday_bot.py` alla riga ~25:

```python
PRODUCTS = [
    {
        "url": "https://www.nike.com/it/t/air-jordan-1-...",
        "sizes": ["42", "42.5", "43"],
        "max_price": 180.0,
        "name": "AJ1 Chicago",
        "color": None
    }
]
```

## 🎯 Utilizzo

### Test Preliminare
```bash
python nike_clickday_bot.py --test-mode
```

### Clickday Reale
```bash
python nike_clickday_bot.py
```

## 📱 Setup Gmail 2FA

1. Vai su [myaccount.google.com](https://myaccount.google.com)
2. **Sicurezza** → **Verifica in due passaggi** → **ATTIVA**
3. **Password per le app** → **Posta** → **Genera**
4. Copia la password di 16 caratteri nel file .env

## 🤖 Setup Telegram Bot

1. Cerca **@BotFather** su Telegram
2. Invia `/newbot`
3. Scegli nome e username
4. Copia il **TOKEN**
5. Manda messaggio al tuo bot
6. Vai su `https://api.telegram.org/bot{TOKEN}/getUpdates`
7. Copia il **chat_id**

## 🔧 Risoluzione Problemi

### ChromeDriver
```bash
pip install --upgrade webdriver-manager
```

### Selettori Non Trovati
- Aggiorna i selettori in `nike_clickday_bot.py`
- Controlla con F12 la struttura HTML

### Login Fallito
- Verifica email/password Nike
- Testa login manuale prima del bot

## 📋 File Inclusi

- `nike_clickday_bot.py` - Bot principale
- `setup.py` - Setup automatico
- `config.env` - Template configurazione
- `requirements.txt` - Dipendenze Python
- `test_gmail.py` - Test Gmail 2FA
- `test_telegram.py` - Test Telegram
- `test_bot.py` - Test bot completo

## ⚠️ Avvertenze

- **Testa sempre** su prodotti economici prima
- **Non condividere** mai il file .env
- **Rispetta** i Terms of Service Nike
- **Usa responsabilmente** - non per spam/abusi

## 🏁 Pronto per il Clickday!

Una volta completati tutti i test, il bot è pronto per i clickday reali. 

**Buona fortuna! 🎯**