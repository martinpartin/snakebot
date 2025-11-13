# 🐍 Snake Bot

En intelligent Python-bot kollektion som kan spille multiplayer Snake-spillet på https://snake-gruppe-2.azurewebsites.net/

## ✨ Funksjoner

- ✅ **Socket.IO-tilkobling** til spillet (den eneste som faktisk fungerer!)
- ✅ **Automatisk bevegelse** mot nærmeste mat
- ✅ **Kollisjonsdeteksjon** (vegger, hindringer, andre slanger)
- ✅ **Intelligent retningsvalg** og overlevelsesstrategier
- ✅ **Sanntids spilllogikk** med poengscoring
- ✅ **Omfattende logging** og feilhåndtering

## 🚀 Quick Start

1. **Installer avhengigheter:**
```bash
pip3 install -r requirements.txt
```

2. **Kjør botten:**
```bash
python3 launcher.py
```

3. **Velg Socket.IO Bot (alternativ 1)** - dette er den som faktisk fungerer!

## 🎮 Bot-typer

### 🎯 Socket.IO Bot (socketio_snake_bot.py) - **ANBEFALES!**
- **Status:** ✅ Fungerer perfekt med spillet
- **Kommunikasjon:** Socket.IO (som spillet bruker)
- **AI:** Intelligent mat-søking og kollisjonsunngåelse
- **Resultat:** Kobler seg til spillet og scorer poeng!

### 🤖 Grunnleggende Bot (snake_bot.py)
- **Status:** ❌ Fungerer ikke med spillet (feil protokoll)
- **Kommunikasjon:** Vanlige WebSockets
- **AI:** Enkel retningslogikk
- **Bruk:** Læring og forståelse av WebSocket-logikk

### 🧠 Avansert Bot (advanced_snake_bot.py)
- **Status:** ❌ Fungerer ikke med spillet (feil protokoll)
- **Kommunikasjon:** Vanlige WebSockets 
- **AI:** A* pathfinding, avanserte algoritmer
- **Bruk:** Eksempel på sofistikert spillogikk

### 🔧 Test Connection (test_connection.py)
- **Status:** ✅ Fungerer for debugging
- **Funksjon:** Tester ulike forbindelsestyper og API-endepunkter

## 🎯 Socket.IO Bot AI-logikk

Den fungerende botten bruker en enkel men effektiv AI-strategi:

1. **Målsøking**: Finner nærmeste mat ved hjelp av Manhattan-avstand
2. **Sikkerhet**: Unngår kollisjoner med vegger, hindringer og andre slanger  
3. **Retningsprioritet**: Prioriterer bevegelse mot maten
4. **Anti-reverse**: Unngår å gå bakover i egen slange
5. **Nødfallsstrategi**: Velger tilfeldige trygge retninger når alt annet feiler

## 🛠 Teknisk implementering

### Hovedfiler:
- `socketio_snake_bot.py` - Den fungerende botten med Socket.IO
- `snake_bot.py` - Grunnleggende WebSocket-implementering (læring)
- `advanced_snake_bot.py` - Avanserte algoritmer (eksempel)
- `launcher.py` - Enkel meny for å velge bot-type
- `test_connection.py` - Debug og forbindelsestest

### Avhengigheter:
```
python-socketio>=5.8.0  # Socket.IO klient
aiohttp>=3.8.0          # HTTP-klient for Socket.IO
websockets>=10.4        # WebSocket-støtte (for de andre bottene)
requests>=2.28.0        # HTTP-forespørsler
asyncio                 # Asynkron programmering
```

## 🎮 Spill-demonstrasjon

Når Socket.IO-botten kjører, vil du se output som:
```
2025-11-13 12:03:47,302 - INFO - 🏃 Spiller status - Lever: True, Poeng: 10
2025-11-13 12:03:47,303 - INFO - 🎯 Beregnet beste retning: RIGHT
2025-11-13 12:03:47,306 - DEBUG - 🎮 Sendte retning: RIGHT
```

Botten:
- Kobler seg til spillet som "PythonAI_Champion"  
- Mottar spilltilstand hvert 150ms
- Beregner beste retning basert på matposisjon og sikkerhet
- Sender bevegelser til spillet
- Scorer poeng når den spiser mat!

## ⚙️ Tilpasning

Du kan enkelt tilpasse Socket.IO-botten ved å:

1. **Endre bot-navn:** 
```python
bot = SocketIOSnakeBot("DittBotNavn")
```

2. **Justere AI-logikk:**
Rediger `calculate_best_direction()` metoden for forskjellige strategier

3. **Loggingsnivå:**
```python
logging.basicConfig(level=logging.INFO)  # eller DEBUG for mer info
```

## 🏆 Testresultater

Den fungerende Socket.IO-botten har blitt testet og bekreftet å:
- ✅ Koble til spillet på https://snake-gruppe-2.azurewebsites.net/
- ✅ Motta sanntids spilltilstand
- ✅ Beregne intelligente trekk
- ✅ Spise mat og score 10+ poeng
- ✅ Interagere med menneskelige spillere
- ✅ Unngå kollisjoner

## 🐛 Feilsøking

### Bot kobler ikke til:
1. Sjekk internettforbindelse
2. Verifiser at spillserveren er tilgjengelig på https://snake-gruppe-2.azurewebsites.net/
3. Bruk test_connection.py for å debug forbindelser

### Import errors:
```bash
pip3 install -r requirements.txt
```

### SSL warnings:
Dette er normalt og påvirker ikke funksjonaliteten.

## 🚀 Fremtidige forbedringer

For Socket.IO-botten:
- [ ] Mer avanserte AI-algoritmer (A*, minimax)  
- [ ] Predikering av andre spilleres bevegelser
- [ ] Optimalisering for lengre overlevelse
- [ ] Teamplay-strategier
- [ ] Machine learning for å lære fra spill

## 📜 Lisens og bruk

Dette prosjektet er laget for læring og demonstrasjon av:
- Socket.IO kommunikasjon i Python
- Sanntids spilllogikk
- AI-algoritmer for spill
- Asynkron programmering med asyncio

Koden er fri å bruke og modifisere for læring og ikke-kommersielle formål.