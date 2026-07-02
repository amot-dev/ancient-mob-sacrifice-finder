from typing import Literal

from models import Item, RuneData


# Global variables to keep persistent data
sheets_data: dict[str, list[Item]] = {}
mob_dict: dict[str, RuneData] = {}
RUNE_COLS: list[Literal['B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J']] = ['B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J']
