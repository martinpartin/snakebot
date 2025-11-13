#!/usr/bin/env python3
"""
Socket.IO Snake Bot for https://snake-gruppe-2.azurewebsites.net/
Bruker Socket.IO for kommunikasjon i stedet for vanlige WebSockets
"""

import asyncio
import socketio
import logging
from typing import List, Dict, Optional, Set
from dataclasses import dataclass
from enum import Enum
import random

# Sett opp logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class Direction(Enum):
    UP = "UP"
    DOWN = "DOWN"
    LEFT = "LEFT"
    RIGHT = "RIGHT"

@dataclass
class Position:
    x: int
    y: int
    
    def __add__(self, other):
        return Position(self.x + other.x, self.y + other.y)
    
    def __eq__(self, other):
        return isinstance(other, Position) and self.x == other.x and self.y == other.y
    
    def __hash__(self):
        return hash((self.x, self.y))
    
    def manhattan_distance(self, other):
        return abs(self.x - other.x) + abs(self.y - other.y)

class SocketIOSnakeBot:
    def __init__(self, player_name: str = "SocketIOBot"):
        self.player_name = player_name
        self.sio = socketio.AsyncClient()
        self.player_id = None
        self.game_state = None
        self.connected = False
        
        self.directions = {
            Direction.UP: Position(0, -1),
            Direction.DOWN: Position(0, 1),
            Direction.LEFT: Position(-1, 0),
            Direction.RIGHT: Position(1, 0)
        }
        
        self.opposite_directions = {
            Direction.UP: Direction.DOWN,
            Direction.DOWN: Direction.UP,
            Direction.LEFT: Direction.RIGHT,
            Direction.RIGHT: Direction.LEFT
        }
        
        self.last_direction = None
        
        # Registrer event handlers
        self.register_events()
    
    def register_events(self):
        """Registrerer Socket.IO event handlers"""
        
        @self.sio.event
        async def connect():
            logger.info("✅ Koblet til Socket.IO server")
            self.connected = True
            
        @self.sio.event
        async def disconnect():
            logger.info("❌ Koblet fra Socket.IO server")
            self.connected = False
            
        @self.sio.event
        async def playerJoined(data):
            logger.info(f"🎮 Spilleren ble med: {data}")
            if 'id' in data:
                self.player_id = data['id']
                logger.info(f"Min spiller-ID: {self.player_id}")
        
        @self.sio.event 
        async def gameState(state):
            logger.info(f"📊 Mottok spilltilstand: {len(state.get('players', []))} spillere")
            logger.debug(f"Full spilltilstand: {state}")
            self.game_state = state
            await self.make_move()
        
        @self.sio.event
        async def playerList(players):
            logger.info(f"📋 Spillerliste oppdatert: {len(players)} spillere")
            for player in players:
                logger.debug(f"  - {player.get('name', '?')}: {player.get('score', 0)} poeng")
        
        # Håndter andre events for debugging
        @self.sio.event
        async def connect_error(data):
            logger.error(f"🔌 Tilkoblingsfeil: {data}")
        
        @self.sio.on('*')
        async def catch_all(event, data):
            logger.debug(f"🔔 Ukjent event '{event}': {data}")
    
    async def connect_to_server(self, url: str = "https://snake-gruppe-2.azurewebsites.net"):
        """Kobler til Socket.IO serveren"""
        try:
            logger.info(f"🔌 Kobler til {url}")
            await self.sio.connect(url)
            return True
        except Exception as e:
            logger.error(f"❌ Kunne ikke koble til: {e}")
            return False
    
    async def join_game(self):
        """Blir med i spillet"""
        if self.connected:
            logger.info(f"🚀 Blir med i spillet som '{self.player_name}'")
            await self.sio.emit('joinGame', self.player_name)
        else:
            logger.error("❌ Ikke koblet til server")
    
    async def send_direction(self, direction: Direction):
        """Sender bevegelseskommando"""
        if self.connected:
            await self.sio.emit('changeDirection', direction.value)
            self.last_direction = direction
            logger.debug(f"🎮 Sendte retning: {direction.value}")
    
    def get_my_player(self) -> Optional[Dict]:
        """Henter min spillerinformasjon"""
        if not self.game_state or not self.player_id:
            return None
        
        for player in self.game_state.get('players', []):
            if player.get('id') == self.player_id:
                return player
        return None
    
    def get_my_snake(self) -> Optional[List[Position]]:
        """Henter min slange"""
        player = self.get_my_player()
        if player and 'snake' in player:
            return [Position(pos['x'], pos['y']) for pos in player['snake']]
        return None
    
    def get_food_positions(self) -> List[Position]:
        """Henter alle matposisjoner"""
        if not self.game_state:
            return []
        return [Position(food['x'], food['y']) for food in self.game_state.get('food', [])]
    
    def get_all_occupied_positions(self) -> Set[Position]:
        """Henter alle opptatte posisjoner (alle slangekropper)"""
        occupied = set()
        
        if not self.game_state:
            return occupied
        
        for player in self.game_state.get('players', []):
            if 'snake' in player and len(player['snake']) > 0:
                for pos in player['snake']:
                    occupied.add(Position(pos['x'], pos['y']))
        
        return occupied
    
    def is_safe_position(self, pos: Position) -> bool:
        """Sjekker om en posisjon er trygg"""
        # Sjekk grenser (anta 40x30 basert på JavaScript)
        if pos.x < 0 or pos.x >= 40 or pos.y < 0 or pos.y >= 30:
            return False
        
        # Sjekk kollisjoner med andre slanger
        occupied = self.get_all_occupied_positions()
        return pos not in occupied
    
    def find_nearest_food(self) -> Optional[Position]:
        """Finner nærmeste mat"""
        my_snake = self.get_my_snake()
        if not my_snake:
            return None
        
        head = my_snake[0]
        food_positions = self.get_food_positions()
        
        if not food_positions:
            return None
        
        nearest_food = None
        min_distance = float('inf')
        
        for food in food_positions:
            distance = head.manhattan_distance(food)
            if distance < min_distance:
                min_distance = distance
                nearest_food = food
        
        return nearest_food
    
    def get_safe_directions(self, position: Position) -> List[Direction]:
        """Henter alle trygge retninger fra en posisjon"""
        safe_directions = []
        
        for direction in Direction:
            next_pos = position + self.directions[direction]
            if self.is_safe_position(next_pos):
                safe_directions.append(direction)
        
        return safe_directions
    
    def calculate_direction_to_target(self, current: Position, target: Position) -> List[Direction]:
        """Beregner prioriterte retninger for å nå et mål"""
        directions = []
        
        # Horizontal bevegelse
        if target.x > current.x:
            directions.append(Direction.RIGHT)
        elif target.x < current.x:
            directions.append(Direction.LEFT)
        
        # Vertical bevegelse
        if target.y > current.y:
            directions.append(Direction.DOWN)
        elif target.y < current.y:
            directions.append(Direction.UP)
        
        return directions
    
    def calculate_best_direction(self) -> Direction:
        """Hovedlogikk for å beregne beste retning"""
        my_snake = self.get_my_snake()
        if not my_snake:
            return Direction.UP
        
        head = my_snake[0]
        safe_directions = self.get_safe_directions(head)
        
        # Hvis ingen trygge retninger, prøv hvilken som helst
        if not safe_directions:
            logger.warning("⚠️ Ingen trygge retninger!")
            return random.choice(list(Direction))
        
        # Ikke gå bakover hvis mulig
        filtered_directions = [d for d in safe_directions 
                             if self.last_direction is None or 
                             d != self.opposite_directions.get(self.last_direction)]
        
        if filtered_directions:
            safe_directions = filtered_directions
        
        # Finn nærmeste mat
        target_food = self.find_nearest_food()
        
        if target_food:
            # Prøv å bevege seg mot maten
            preferred_directions = self.calculate_direction_to_target(head, target_food)
            
            for direction in preferred_directions:
                if direction in safe_directions:
                    return direction
        
        # Hvis vi ikke kan gå mot mat, velg tilfeldig trygg retning
        return random.choice(safe_directions)
    
    async def make_move(self):
        """Gjør et trekk basert på nåværende spilltilstand"""
        player = self.get_my_player()
        if not player:
            logger.warning("⚠️ Kunne ikke finne min spiller i spilltilstanden")
            return
        
        logger.info(f"🏃 Spiller status - Lever: {player.get('alive', False)}, Poeng: {player.get('score', 0)}")
        
        # Sjekk om vi lever
        if not player.get('alive', False):
            logger.info("💀 Døde, prøver å respawne...")
            await self.sio.emit('respawn')
            return
        
        # Beregn beste retning
        best_direction = self.calculate_best_direction()
        logger.info(f"🎯 Beregnet beste retning: {best_direction.value}")
        await self.send_direction(best_direction)
    
    async def run(self):
        """Hovedfunksjon for å kjøre botten"""
        logger.info(f"🐍 Starter {self.player_name}")
        
        # Prøv å koble til
        if not await self.connect_to_server():
            logger.error("❌ Kunne ikke koble til server")
            return
        
        # Bli med i spillet
        await self.join_game()
        
        # Hold forbindelsen levende
        try:
            logger.info("🔄 Bot kjører... Trykk Ctrl+C for å stoppe")
            while self.connected:
                await asyncio.sleep(0.1)  # Kort pause for å ikke blokkere
                
        except KeyboardInterrupt:
            logger.info("🛑 Bot stoppet av bruker")
        finally:
            await self.sio.disconnect()

async def main():
    """Hovedfunksjon"""
    bot = SocketIOSnakeBot("PythonAI_Bot")
    await bot.run()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 Bot stoppet av bruker")
    except Exception as e:
        print(f"❌ Feil: {e}")