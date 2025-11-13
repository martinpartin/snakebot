#!/usr/bin/env python3
"""
Advanced Snake Bot med forbedret AI-logikk
Inkluderer A* pathfinding og forbedret beslutningstagning
"""

import asyncio
import websockets
import json
import logging
from typing import List, Dict, Tuple, Optional, Set
from dataclasses import dataclass
from enum import Enum
import heapq
import random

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

class AdvancedSnakeBot:
    def __init__(self, player_name: str = "AdvancedBot"):
        self.player_name = player_name
        self.websocket = None
        self.board_width = 20
        self.board_height = 20
        self.snakes = {}
        self.food = []
        self.obstacles = []
        self.my_snake_id = None
        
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
        self.survival_mode = False
    
    async def connect(self, url: str):
        try:
            self.websocket = await websockets.connect(url)
            logger.info(f"Koblet til {url}")
            return True
        except Exception as e:
            logger.error(f"Kunne ikke koble til {url}: {e}")
            return False
    
    async def send_message(self, message: dict):
        if self.websocket:
            await self.websocket.send(json.dumps(message))
    
    async def join_game(self):
        join_message = {"type": "join", "playerName": self.player_name}
        await self.send_message(join_message)
        logger.info(f"Sender join-forespørsel for {self.player_name}")
    
    async def send_direction(self, direction: Direction):
        move_message = {"type": "move", "direction": direction.value}
        await self.send_message(move_message)
        self.last_direction = direction
        logger.debug(f"Beveger seg: {direction.value}")
    
    def update_game_state(self, data: dict):
        try:
            if "gameState" in data:
                state = data["gameState"]
                self.board_width = state.get("width", 20)
                self.board_height = state.get("height", 20)
                self.snakes = state.get("snakes", {})
                
                # Parse mat og hindringer
                self.food = [Position(f["x"], f["y"]) for f in state.get("food", [])]
                self.obstacles = [Position(o["x"], o["y"]) for o in state.get("obstacles", [])]
            
            if "playerId" in data:
                self.my_snake_id = data["playerId"]
                
        except Exception as e:
            logger.error(f"Feil ved oppdatering av spilltilstand: {e}")
    
    def get_my_snake(self) -> Optional[List[Position]]:
        if self.my_snake_id and self.my_snake_id in self.snakes:
            snake_data = self.snakes[self.my_snake_id]
            if "body" in snake_data:
                return [Position(pos["x"], pos["y"]) for pos in snake_data["body"]]
        return None
    
    def get_occupied_positions(self) -> Set[Position]:
        """Henter alle opptatte posisjoner på brettet"""
        occupied = set()
        
        # Legg til hindringer
        occupied.update(self.obstacles)
        
        # Legg til alle slangekropper
        for snake_id, snake_data in self.snakes.items():
            if "body" in snake_data:
                for pos in snake_data["body"]:
                    occupied.add(Position(pos["x"], pos["y"]))
        
        return occupied
    
    def is_valid_position(self, pos: Position, occupied_positions: Set[Position] = None) -> bool:
        """Sjekker om en posisjon er gyldig"""
        if occupied_positions is None:
            occupied_positions = self.get_occupied_positions()
        
        # Sjekk grenser
        if pos.x < 0 or pos.x >= self.board_width or pos.y < 0 or pos.y >= self.board_height:
            return False
        
        # Sjekk om posisjon er opptatt
        return pos not in occupied_positions
    
    def a_star_path(self, start: Position, goal: Position) -> Optional[List[Position]]:
        """A* pathfinding-algoritme for å finne optimal sti"""
        if not self.is_valid_position(goal):
            return None
        
        occupied = self.get_occupied_positions()
        
        # Fjern målet fra opptatte posisjoner hvis det er mat
        if goal in self.food:
            occupied.discard(goal)
        
        open_set = [(0, start)]
        came_from = {}
        g_score = {start: 0}
        f_score = {start: start.manhattan_distance(goal)}
        
        visited = set()
        
        while open_set:
            current = heapq.heappop(open_set)[1]
            
            if current in visited:
                continue
            visited.add(current)
            
            if current == goal:
                # Rekonstruer sti
                path = []
                while current in came_from:
                    path.append(current)
                    current = came_from[current]
                return path[::-1]  # Reverser for å få riktig rekkefølge
            
            for direction in self.directions.values():
                neighbor = current + direction
                
                if not self.is_valid_position(neighbor, occupied):
                    continue
                
                tentative_g = g_score[current] + 1
                
                if neighbor not in g_score or tentative_g < g_score[neighbor]:
                    came_from[neighbor] = current
                    g_score[neighbor] = tentative_g
                    f_score[neighbor] = tentative_g + neighbor.manhattan_distance(goal)
                    heapq.heappush(open_set, (f_score[neighbor], neighbor))
        
        return None  # Ingen sti funnet
    
    def get_safe_directions(self, position: Position) -> List[Direction]:
        """Henter alle trygge retninger fra en gitt posisjon"""
        safe_directions = []
        occupied = self.get_occupied_positions()
        
        for direction in Direction:
            next_pos = position + self.directions[direction]
            if self.is_valid_position(next_pos, occupied):
                safe_directions.append(direction)
        
        return safe_directions
    
    def calculate_space_available(self, position: Position, max_depth: int = 10) -> int:
        """Beregner tilgjengelig plass fra en posisjon (flood fill)"""
        if not self.is_valid_position(position):
            return 0
        
        visited = set()
        queue = [position]
        occupied = self.get_occupied_positions()
        
        while queue and len(visited) < max_depth:
            current = queue.pop(0)
            if current in visited:
                continue
            
            visited.add(current)
            
            for direction in self.directions.values():
                neighbor = current + direction
                if (neighbor not in visited and 
                    self.is_valid_position(neighbor, occupied) and 
                    neighbor not in queue):
                    queue.append(neighbor)
        
        return len(visited)
    
    def find_best_food(self) -> Optional[Position]:
        """Finner beste mat basert på avstand og tilgjengelighet"""
        my_snake = self.get_my_snake()
        if not my_snake or not self.food:
            return None
        
        head = my_snake[0]
        best_food = None
        best_score = float('-inf')
        
        for food_pos in self.food:
            # Sjekk om vi kan nå maten
            path = self.a_star_path(head, food_pos)
            if path:
                # Score basert på avstand og tilgjengelig plass etter å ha spist
                distance = len(path)
                space_after = self.calculate_space_available(food_pos, 15)
                
                # Prioriter nære mål med mye plass
                score = space_after - distance * 2
                
                if score > best_score:
                    best_score = score
                    best_food = food_pos
        
        return best_food
    
    def emergency_survival_direction(self, head: Position) -> Direction:
        """Finner retning som gir mest overlevelsessjanse i nødsituasjoner"""
        directions_with_space = []
        
        for direction in Direction:
            # Ikke gå bakover
            if (self.last_direction and 
                direction == self.opposite_directions[self.last_direction]):
                continue
            
            next_pos = head + self.directions[direction]
            if self.is_valid_position(next_pos):
                space = self.calculate_space_available(next_pos, 20)
                directions_with_space.append((direction, space))
        
        if directions_with_space:
            # Velg retningen med mest plass
            return max(directions_with_space, key=lambda x: x[1])[0]
        
        # Hvis alt feiler, prøv hvilken som helst gyldig retning
        safe_directions = self.get_safe_directions(head)
        if safe_directions:
            return random.choice(safe_directions)
        
        # Absolutt siste utvei
        return Direction.UP
    
    def calculate_best_direction(self) -> Direction:
        """Hovedlogikk for å beregne beste retning"""
        my_snake = self.get_my_snake()
        if not my_snake:
            return Direction.UP
        
        head = my_snake[0]
        safe_directions = self.get_safe_directions(head)
        
        # Hvis ingen trygge retninger, gå i overlevelsesmodus
        if not safe_directions:
            self.survival_mode = True
            return self.emergency_survival_direction(head)
        
        # Finn beste mat
        target_food = self.find_best_food()
        
        if target_food:
            # Prøv å finne sti til maten
            path = self.a_star_path(head, target_food)
            
            if path and len(path) > 0:
                # Beregn hvilken retning som leder mot første steg i stien
                first_step = path[0]
                for direction, delta in self.directions.items():
                    if head + delta == first_step:
                        self.survival_mode = False
                        return direction
        
        # Hvis ingen sti til mat funnet, velg retning med mest plass
        if safe_directions:
            direction_scores = []
            for direction in safe_directions:
                next_pos = head + self.directions[direction]
                space = self.calculate_space_available(next_pos, 15)
                direction_scores.append((direction, space))
            
            # Velg retningen med mest plass
            best_direction = max(direction_scores, key=lambda x: x[1])[0]
            return best_direction
        
        # Fallback
        return self.emergency_survival_direction(head)
    
    async def game_loop(self):
        try:
            async for message in self.websocket:
                try:
                    data = json.loads(message)
                    message_type = data.get("type", "")
                    
                    if message_type == "gameState":
                        self.update_game_state(data)
                        
                        if self.get_my_snake():
                            best_direction = self.calculate_best_direction()
                            await self.send_direction(best_direction)
                    
                    elif message_type == "playerJoined":
                        if data.get("playerId"):
                            self.my_snake_id = data["playerId"]
                            logger.info(f"Ble med i spillet som spiller: {self.my_snake_id}")
                    
                    elif message_type == "gameOver":
                        logger.info("Spillet er over!")
                        if data.get("winner"):
                            logger.info(f"Vinner: {data['winner']}")
                        break
                    
                    elif message_type == "error":
                        logger.error(f"Feil fra server: {data.get('message', 'Ukjent feil')}")
                
                except json.JSONDecodeError:
                    logger.error("Kunne ikke dekode JSON-melding")
                except Exception as e:
                    logger.error(f"Feil ved behandling av melding: {e}")
                    
        except websockets.exceptions.ConnectionClosed:
            logger.info("WebSocket-tilkobling lukket")
        except Exception as e:
            logger.error(f"Feil i spillløkke: {e}")
    
    async def run(self):
        logger.info(f"Starter avansert bot: {self.player_name}")
        
        websocket_urls = [
            "wss://snake-gruppe-2.azurewebsites.net/ws",
            "wss://snake-gruppe-2.azurewebsites.net/websocket", 
            "wss://snake-gruppe-2.azurewebsites.net/",
            "ws://snake-gruppe-2.azurewebsites.net/ws"
        ]
        
        connected = False
        for url in websocket_urls:
            try:
                logger.info(f"Prøver å koble til {url}")
                if await self.connect(url):
                    connected = True
                    break
            except Exception:
                continue
        
        if not connected:
            logger.error("Kunne ikke koble til noen WebSocket-endepunkter")
            return
        
        await self.join_game()
        await self.game_loop()

async def main():
    bot = AdvancedSnakeBot("AI_Advanced_Bot")
    await bot.run()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 Avansert bot stoppet av bruker")
    except Exception as e:
        print(f"❌ Feil: {e}")