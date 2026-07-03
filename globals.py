from logging import getLogger
import os
from typing import Literal

from models import Item, RuneData


logger = getLogger("uvicorn.error")

CACHE_FULL_MOB = os.getenv("CACHE_FULL_MOB", "false").lower() == "true"
PREWARM_CACHE = os.getenv("PREWARM_CACHE", "false").lower() == "true"

# Global variables to keep persistent data
sheets_data: dict[str, list[Item]] = {}
mob_dict: dict[str, RuneData] = {}
RUNE_COLS: list[Literal['B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J']] = ['B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J']
