#!/usr/bin/env python3
"""
Test-skript for å utforske Snake-spillet API og teste forbindelse
"""

import asyncio
import websockets
import json
import requests
from typing import List

async def test_websocket_connection(url: str) -> bool:
    """Tester WebSocket-forbindelse"""
    try:
        print(f"🔗 Testing WebSocket: {url}")
        websocket = await websockets.connect(url)
        print(f"✅ Successfully connected to {url}")
        
        # Send en test-melding
        test_message = {"type": "ping"}
        await websocket.send(json.dumps(test_message))
        
        # Vent på svar i 3 sekunder
        try:
            response = await asyncio.wait_for(websocket.recv(), timeout=3.0)
            print(f"📨 Response: {response}")
            await websocket.close()
            return True
        except asyncio.TimeoutError:
            print("⏱️ No response within timeout")
            await websocket.close()
            return True  # Forbindelse funker, men ingen svar
            
    except Exception as e:
        print(f"❌ Failed to connect to {url}: {e}")
        return False

async def explore_game_api():
    """Utforsker spillet API"""
    print("🐍 Snake Bot API Explorer")
    print("=" * 50)
    
    # Test HTTP-endepunkter først
    base_url = "https://snake-gruppe-2.azurewebsites.net"
    
    print(f"\n📡 Testing HTTP endpoints at {base_url}")
    try:
        response = requests.get(base_url, timeout=10)
        print(f"✅ HTTP Status: {response.status_code}")
        print(f"📄 Content length: {len(response.text)} bytes")
        
        # Søk etter WebSocket-relatert innhold
        content = response.text.lower()
        if "websocket" in content or "ws://" in content or "wss://" in content:
            print("🎯 Found WebSocket references in HTML")
        
    except Exception as e:
        print(f"❌ HTTP request failed: {e}")
    
    # Test forskjellige WebSocket URLs
    print(f"\n🔌 Testing WebSocket endpoints")
    websocket_urls = [
        "wss://snake-gruppe-2.azurewebsites.net/ws",
        "wss://snake-gruppe-2.azurewebsites.net/websocket",
        "wss://snake-gruppe-2.azurewebsites.net/game",
        "wss://snake-gruppe-2.azurewebsites.net/",
        "ws://snake-gruppe-2.azurewebsites.net/ws",
        "ws://snake-gruppe-2.azurewebsites.net/websocket",
    ]
    
    working_urls = []
    for url in websocket_urls:
        if await test_websocket_connection(url):
            working_urls.append(url)
    
    print(f"\n✅ Working WebSocket URLs: {len(working_urls)}")
    for url in working_urls:
        print(f"  • {url}")
    
    if working_urls:
        print(f"\n🎮 Testing game interaction with {working_urls[0]}")
        await test_game_interaction(working_urls[0])

async def test_game_interaction(websocket_url: str):
    """Tester grunnleggende spillinteraksjon"""
    try:
        websocket = await websockets.connect(websocket_url)
        print(f"🎯 Connected to game at {websocket_url}")
        
        # Prøv å bli med i spillet
        join_message = {
            "type": "join",
            "playerName": "TestBot"
        }
        await websocket.send(json.dumps(join_message))
        print(f"📤 Sent join request: {join_message}")
        
        # Lytt etter meldinger i 10 sekunder
        print("👂 Listening for messages...")
        try:
            for i in range(10):  # Max 10 meldinger
                message = await asyncio.wait_for(websocket.recv(), timeout=2.0)
                try:
                    data = json.loads(message)
                    print(f"📨 Message {i+1}: {json.dumps(data, indent=2)}")
                    
                    # Hvis vi får spilltilstand, send en bevegelse
                    if data.get("type") == "gameState" and i == 0:
                        move_message = {
                            "type": "move", 
                            "direction": "UP"
                        }
                        await websocket.send(json.dumps(move_message))
                        print(f"📤 Sent move: {move_message}")
                        
                except json.JSONDecodeError:
                    print(f"📨 Non-JSON message: {message}")
                    
        except asyncio.TimeoutError:
            print("⏱️ No more messages received")
            
        await websocket.close()
            
    except Exception as e:
        print(f"❌ Game interaction test failed: {e}")

def analyze_network_requests():
    """Analyserer nettverksforespørsler"""
    print("\n🔍 Network Analysis")
    print("-" * 30)
    
    try:
        # Sjekk HTTPS-sertifikat
        import ssl
        import socket
        
        hostname = "snake-gruppe-2.azurewebsites.net"
        context = ssl.create_default_context()
        
        with socket.create_connection((hostname, 443)) as sock:
            with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                cert = ssock.getpeercert()
                print(f"🔒 SSL Certificate valid for: {cert.get('subject')}")
                
    except Exception as e:
        print(f"🔒 SSL check failed: {e}")

if __name__ == "__main__":
    try:
        asyncio.run(explore_game_api())
        analyze_network_requests()
    except KeyboardInterrupt:
        print("\n🛑 Exploration stopped by user")
    except Exception as e:
        print(f"❌ Error: {e}")