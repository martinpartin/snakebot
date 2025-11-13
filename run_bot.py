#!/usr/bin/env python3
"""
Enkel oppstart for Socket.IO Snake Bot
Kjører direkte den fungerende botten
"""

import asyncio
from socketio_snake_bot import SocketIOSnakeBot

def main():
    print("🐍 Starter Snake Bot...")
    print("Kobler til https://snake-gruppe-2.azurewebsites.net/")
    print("Trykk Ctrl+C for å stoppe\n")
    
    bot = SocketIOSnakeBot("PythonAI_Bot")
    asyncio.run(bot.run())

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n🛑 Bot stoppet av bruker")
    except Exception as e:
        print(f"❌ Feil: {e}")
        print("💡 Sjekk at du har installert avhengigheter: pip3 install -r requirements.txt")