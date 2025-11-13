#!/usr/bin/env python3
"""
Snake Bot Launcher
Velg hvilken bot du vil kjøre
"""

import asyncio
import sys
from snake_bot import SnakeBot
from advanced_snake_bot import AdvancedSnakeBot
from socketio_snake_bot import SocketIOSnakeBot

def print_banner():
    print("""
🐍 SNAKE BOT LAUNCHER 🐍
========================

Velg hvilken bot du vil kjøre:

1. 🎯 Socket.IO Bot (socketio_snake_bot.py) - ANBEFALES!
   - Fungerer med det faktiske spillet
   - Socket.IO kommunikasjon
   - Intelligent AI som scorer poeng!

2. 🤖 Grunnleggende Bot (snake_bot.py)
   - Enkel WebSocket-tilnærming  
   - God for læring (fungerer ikke med spillet)

3. 🧠 Avansert Bot (advanced_snake_bot.py)
   - A* pathfinding
   - Avansert AI (fungerer ikke med spillet)

4. 🔧 Test Forbindelse (test_connection.py)
   - Sjekk API-endepunkter
   - Debug forbindelser

5. ❌ Avslutt

========================
""")

async def run_socketio_bot():
    print("\n🎯 Starter Socket.IO bot...")
    bot = SocketIOSnakeBot("PythonAI_Champion")
    await bot.run()

async def run_basic_bot():
    print("\n🤖 Starter grunnleggende bot...")
    bot = SnakeBot("BasicBot_v1")
    await bot.run()

async def run_advanced_bot():
    print("\n🧠 Starter avansert bot...")
    bot = AdvancedSnakeBot("AdvancedBot_v1")
    await bot.run()

def run_connection_test():
    print("\n🔧 Starter forbindelsestest...")
    import test_connection
    asyncio.run(test_connection.explore_game_api())

def get_custom_bot_name():
    name = input("Skriv inn bot-navn (eller trykk Enter for standard): ").strip()
    return name if name else None

async def main():
    print_banner()
    
    while True:
        try:
            choice = input("Velg alternativ (1-5): ").strip()
            
            if choice == "1":
                custom_name = get_custom_bot_name()
                print(f"\n🎯 Starter Socket.IO bot...")
                if custom_name:
                    bot = SocketIOSnakeBot(custom_name)
                else:
                    bot = SocketIOSnakeBot("PythonAI_Champion")
                await bot.run()
                break
                
            elif choice == "2":
                custom_name = get_custom_bot_name()
                print(f"\n🤖 Starter grunnleggende bot...")
                if custom_name:
                    bot = SnakeBot(custom_name)
                else:
                    bot = SnakeBot("BasicBot_v1")
                await bot.run()
                break
                
            elif choice == "3":
                custom_name = get_custom_bot_name()
                print(f"\n🧠 Starter avansert bot...")
                if custom_name:
                    bot = AdvancedSnakeBot(custom_name)
                else:
                    bot = AdvancedSnakeBot("AdvancedBot_v1") 
                await bot.run()
                break
                
            elif choice == "4":
                run_connection_test()
                break
                
            elif choice == "5":
                print("👋 Ha det!")
                sys.exit(0)
                
            else:
                print("❌ Ugyldig valg. Prøv igjen.")
                
        except KeyboardInterrupt:
            print("\n👋 Avbrutt av bruker")
            break
        except EOFError:
            print("\n👋 Ha det!")
            break
        except Exception as e:
            print(f"❌ Feil: {e}")
            break

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 Launcher stoppet")
    except Exception as e:
        print(f"❌ Launcher feil: {e}")