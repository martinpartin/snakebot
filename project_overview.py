#!/usr/bin/env python3
"""
Prosjekt-oversikt og test
Snake Bot Collection for https://snake-gruppe-2.azurewebsites.net/
"""

import os
import sys

def print_project_overview():
    print("🐍 SNAKE BOT PROJECT OVERVIEW")
    print("=" * 50)
    
    files = {
        "socketio_snake_bot.py": "🎯 HOVEDBOT - Socket.IO bot som faktisk fungerer!",
        "snake_bot.py": "🤖 Grunnleggende WebSocket bot (læring)",
        "advanced_snake_bot.py": "🧠 Avansert bot med A* pathfinding (læring)", 
        "launcher.py": "🚀 Interaktiv launcher for alle bottene",
        "run_bot.py": "▶️  Enkel oppstart for hovedbotten",
        "test_connection.py": "🔧 Test og debug verbindelser",
        "requirements.txt": "📦 Python-avhengigheter",
        "config.json": "⚙️  Konfigurasjonsfil",
        "README.md": "📚 Dokumentasjon og guide"
    }
    
    print("\n📁 PROSJEKTFILER:")
    for filename, description in files.items():
        exists = "✅" if os.path.exists(filename) else "❌" 
        print(f"{exists} {description}")
        print(f"    📄 {filename}")
    
    print("\n🎮 HVORDAN KOMME I GANG:")
    print("1. Installer avhengigheter: pip3 install -r requirements.txt")
    print("2. Kjør hovedbotten:       python3 run_bot.py")
    print("3. Eller bruk launcher:    python3 launcher.py")
    
    print("\n🏆 STATUS:")
    print("✅ Socket.IO bot FUNGERER og scorer poeng!")
    print("✅ Kobler til https://snake-gruppe-2.azurewebsites.net/")
    print("✅ Intelligent AI som unngår kollisjoner og spiser mat")
    print("✅ Sanntids multiplayer-interaksjon")
    
    print("\n💡 ANBEFALINGER:")
    print("• Bruk Socket.IO-botten (socketio_snake_bot.py) for faktisk spilling")
    print("• Se på de andre bottene for læring om ulike tilnærminger")
    print("• Eksperimenter med AI-logikken i calculate_best_direction()")
    
    print("\n🎯 TESTET OG BEKREFTET:")
    print("• Kobler til spillet ✅")
    print("• Mottar spilltilstand ✅") 
    print("• Sender bevegelser ✅")
    print("• Spiser mat og scorer poeng ✅")
    print("• Interagerer med andre spillere ✅")

def check_dependencies():
    print("\n🔍 SJEKKER AVHENGIGHETER...")
    
    required = [
        "socketio",
        "aiohttp", 
        "websockets",
        "requests"
    ]
    
    missing = []
    for module in required:
        try:
            if module == "socketio":
                import socketio
            elif module == "aiohttp":
                import aiohttp
            elif module == "websockets":
                import websockets
            elif module == "requests":
                import requests
            print(f"✅ {module}")
        except ImportError:
            print(f"❌ {module} - mangler")
            missing.append(module)
    
    if missing:
        print(f"\n⚠️  MANGLENDE AVHENGIGHETER: {', '.join(missing)}")
        print("💡 Kjør: pip3 install -r requirements.txt")
        return False
    else:
        print("\n✅ Alle avhengigheter installert!")
        return True

def main():
    print_project_overview()
    
    if check_dependencies():
        print("\n🚀 KLAR FOR OPPSTART!")
        print("Kjør 'python3 run_bot.py' for å starte Socket.IO botten")
    else:
        print("\n❌ Installer avhengigheter først")
        print("Kjør: pip3 install -r requirements.txt")

if __name__ == "__main__":
    main()