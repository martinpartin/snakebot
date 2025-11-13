#!/usr/bin/env python3
"""
Snake Bot for https://snake-gruppe-2.azurewebsites.net/
En intelligent bot som kan spille multiplayer Snake-spillet.
"""

import asyncio
import websockets
import json
import logging
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from enum import Enum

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

@dataclass
class GameState:
    board_width: int = 0
    board_height: int = 0
    snakes: Dict = None
    food: List[Position] = None
    obstacles: List[Position] = None
    
    def __post_init__(self):
        if self.snakes is None:
            self.snakes = {}
        if self.food is None:
            self.food = []
        if self.obstacles is None:
            self.obstacles = []

class SnakeBot:
    def __init__(self, player_name: str = "PythonBot"):
        self.player_name = player_name
        self.websocket = None
        self.game_state = GameState()
        self.my_snake_id = None
        
        # Bevegelsesretninger
        self.directions = {
            Direction.UP: Position(0, -1),
            Direction.DOWN: Position(0, 1),
            Direction.LEFT: Position(-1, 0),
            Direction.RIGHT: Position(1, 0)
        }
    
    async def connect(self, url: str = "wss://snake-gruppe-2.azurewebsites.net/"):
        """Kobler til WebSocket serveren"""
        try:
            self.websocket = await websockets.connect(url)
            logger.info(f"Koblet til {url}")
            return True
        except Exception as e:
            logger.error(f"Kunne ikke koble til: {e}")
            return False
    
    async def join_game(self):
        """Blir med i spillet"""
        join_message = {
            "type": "join",
            "playerName": self.player_name
        }
        await self.send_message(join_message)
        logger.info(f"Sender join-forespørsel for {self.player_name}")
    
    async def send_message(self, message: dict):
        """Sender melding til serveren"""
        if self.websocket:
            await self.websocket.send(json.dumps(message))
            logger.debug(f"Sendt: {message}")
    
    async def send_direction(self, direction: Direction):
        """Sender bevegelseskommando"""
        move_message = {
            "type": "move",
            "direction": direction.value
        }
        await self.send_message(move_message)
        logger.debug(f"Beveger seg: {direction.value}")
    
    def update_game_state(self, data: dict):
        """Oppdaterer spilltilstanden basert på mottatt data"""
        try:
            if "gameState" in data:
                state = data["gameState"]
                self.game_state.board_width = state.get("width", 20)
                self.game_state.board_height = state.get("height", 20)
                
                # Oppdater slanger
                if "snakes" in state:
                    self.game_state.snakes = state["snakes"]
                
                # Oppdater mat
                if "food" in state:
                    self.game_state.food = [Position(f["x"], f["y"]) for f in state["food"]]
                
                # Oppdater hindringer
                if "obstacles" in state:
                    self.game_state.obstacles = [Position(o["x"], o["y"]) for o in state["obstacles"]]
            
            # Finn vår slange
            if "playerId" in data:
                self.my_snake_id = data["playerId"]
            
            logger.debug(f"Spilltilstand oppdatert: {len(self.game_state.snakes)} slanger, {len(self.game_state.food)} mat")
            
        except Exception as e:
            logger.error(f"Feil ved oppdatering av spilltilstand: {e}")
    
    def get_my_snake(self) -> Optional[List[Position]]:
        """Henter vår slange"""
        if self.my_snake_id and self.my_snake_id in self.game_state.snakes:
            snake_data = self.game_state.snakes[self.my_snake_id]
            if "body" in snake_data:
                return [Position(pos["x"], pos["y"]) for pos in snake_data["body"]]
        return None
    
    def is_safe_position(self, pos: Position) -> bool:
        """Sjekker om en posisjon er trygg å bevege seg til"""
        # Sjekk grenser
        if (pos.x < 0 or pos.x >= self.game_state.board_width or 
            pos.y < 0 or pos.y >= self.game_state.board_height):
            return False
        
        # Sjekk hindringer
        for obstacle in self.game_state.obstacles:
            if pos.x == obstacle.x and pos.y == obstacle.y:
                return False
        
        # Sjekk alle slanger (inkludert vår egen)
        for snake_id, snake_data in self.game_state.snakes.items():
            if "body" in snake_data:
                for body_part in snake_data["body"]:
                    if pos.x == body_part["x"] and pos.y == body_part["y"]:
                        return False
        
        return True
    
    def find_nearest_food(self) -> Optional[Position]:
        """Finner nærmeste mat"""
        my_snake = self.get_my_snake()
        if not my_snake or not self.game_state.food:
            return None
        
        head = my_snake[0]
        nearest_food = None
        min_distance = float('inf')
        
        for food in self.game_state.food:
            distance = abs(head.x - food.x) + abs(head.y - food.y)  # Manhattan distance
            if distance < min_distance:
                min_distance = distance
                nearest_food = food
        
        return nearest_food
    
    def calculate_best_direction(self) -> Direction:
        """Beregner beste retning basert på enkel AI-logikk"""
        my_snake = self.get_my_snake()
        if not my_snake:
            return Direction.UP  # Default retning
        
        head = my_snake[0]
        
        # Finn nærmeste mat
        target_food = self.find_nearest_food()
        
        # Prioriterte retninger basert på hvor maten er
        preferred_directions = []
        
        if target_food:
            # Beveg seg mot maten
            if target_food.x > head.x:
                preferred_directions.append(Direction.RIGHT)
            elif target_food.x < head.x:
                preferred_directions.append(Direction.LEFT)
            
            if target_food.y > head.y:
                preferred_directions.append(Direction.DOWN)
            elif target_food.y < head.y:
                preferred_directions.append(Direction.UP)
        
        # Legg til alle retninger som backup
        all_directions = [Direction.UP, Direction.DOWN, Direction.LEFT, Direction.RIGHT]
        for direction in all_directions:
            if direction not in preferred_directions:
                preferred_directions.append(direction)
        
        # Velg første trygge retning
        for direction in preferred_directions:
            next_pos = head + self.directions[direction]
            if self.is_safe_position(next_pos):
                return direction
        
        # Hvis ingen retninger er trygge, prøv å finne den minst farlige
        for direction in all_directions:
            next_pos = head + self.directions[direction]
            # Sjekk bare grenser og hindringer, ikke andre slanger
            if (0 <= next_pos.x < self.game_state.board_width and 
                0 <= next_pos.y < self.game_state.board_height):
                safe_from_obstacles = True
                for obstacle in self.game_state.obstacles:
                    if next_pos.x == obstacle.x and next_pos.y == obstacle.y:
                        safe_from_obstacles = False
                        break
                if safe_from_obstacles:
                    return direction
        
        # Siste utvei
        return Direction.UP
    
    async def game_loop(self):
        """Hovedspillløkke"""
        try:
            async for message in self.websocket:
                try:
                    data = json.loads(message)
                    logger.debug(f"Mottatt: {data}")
                    
                    message_type = data.get("type", "")
                    
                    if message_type == "gameState":
                        self.update_game_state(data)
                        
                        # Beregn og send neste trekk
                        if self.get_my_snake():  # Kun hvis vi har en slange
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
        """Starter botten"""
        logger.info(f"Starter {self.player_name}")
        
        # Prøv forskjellige WebSocket URLs
        websocket_urls = [
            "wss://snake-gruppe-2.azurewebsites.net/ws",
            "wss://snake-gruppe-2.azurewebsites.net/websocket",
            "wss://snake-gruppe-2.azurewebsites.net/",
            "ws://snake-gruppe-2.azurewebsites.net/ws",
            "ws://snake-gruppe-2.azurewebsites.net/websocket"
        ]
        
        connected = False
        for url in websocket_urls:
            try:
                logger.info(f"Prøver å koble til {url}")
                if await self.connect(url):
                    connected = True
                    break
            except Exception as e:
                logger.debug(f"Kunne ikke koble til {url}: {e}")
                continue
        
        if not connected:
            logger.error("Kunne ikke koble til noen WebSocket-endepunkter")
            return
        
        await self.join_game()
        await self.game_loop()

async def main():
    """Hovedfunksjon"""
    bot = SnakeBot("AI_Snake_Bot")
    await bot.run()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 Bot stoppet av bruker")
    except Exception as e:
        print(f"❌ Feil: {e}")