from contextlib import asynccontextmanager
import sys
from time import perf_counter
from fastapi import FastAPI, Query
from fastapi.responses import FileResponse
import pandas as pd
from typing import Literal, cast

from globals import CACHE_FULL_MOB, PREWARM_CACHE, logger, mob_dict, RUNE_COLS, sheets_data
from models import CombinationResponse, ComponentsDict, ComponentsResponse, Item, RuneData
from utility import fetch_combinations, get_all_combinations_for_mob


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Loads the Excel file into memory when the server starts."""
    global sheets_data, mob_dict
    logger.info("Loading data.xlsx into memory...")

    try:
        xls = pd.ExcelFile('data.xlsx')
    except FileNotFoundError:
        logger.error("Could not find 'data.xlsx'. Shutting down.")
        return

    # Load Items
    for name in ['Melee Data', 'Armour Data', 'Ranged Data', 'Artifact Data']:
        # Read columns A through J from the sheet, enforcing internal header names 'A', 'B', 'C', etc.
        df = pd.read_excel(xls, sheet_name=name, header=0, usecols="A:J", names=['A'] + RUNE_COLS) # pyright: ignore[reportUnknownMemberType]

        # Convert visual checkmarks into math-ready 1s, and fill any entirely blank cells with 0
        df = df.replace({'✓': 1}).fillna(0)

        # Ensure rune columns are strictly numeric
        for col in RUNE_COLS:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0).astype(int)

        # Create a dummy item named "None" with exactly 0 for all 9 runes
        none_row = pd.DataFrame([['None'] + [0]*9], columns=df.columns)
        df = pd.concat([df, none_row], ignore_index=True)

        # Save to dictionary
        sheets_data[name] = cast(list[Item], df.to_dict('records'))

    # Load Ancient Mobs
    mob_df = pd.read_excel(xls, sheet_name='Ancient Mob Data', header=0, usecols="A:J", names=['A'] + RUNE_COLS) # pyright: ignore[reportUnknownMemberType]
    mob_df = mob_df.fillna(0)
    for col in RUNE_COLS:
        mob_df[col] = pd.to_numeric(mob_df[col], errors='coerce').fillna(0).astype(int)

    for _, row in mob_df.iterrows():
        name = str(row['A']).strip()
        if name and name != '0' and name.lower() != 'nan':
            mob_dict[name] = cast(RuneData, {col: row[col] for col in RUNE_COLS})

    if CACHE_FULL_MOB and PREWARM_CACHE:
        logger.info("Data successfully loaded!")

        # Warm cache (and calculate size)
        logger.info("Warming cache for all mobs...")
        start_time = perf_counter()

        total_bytes = 0
        for mob_name in mob_dict.keys():
            mob_list = get_all_combinations_for_mob(mob_name)
            total_bytes += sys.getsizeof(mob_list)

            for combination in mob_list:
                total_bytes += sys.getsizeof(combination)
                for key, value in combination.items():
                    total_bytes += sys.getsizeof(key)
                    total_bytes += sys.getsizeof(value)

        # Convert bytes to gb for readability
        gb_size = total_bytes / (1024 * 1024 * 1024)
        end_time = perf_counter()
        elapsed_seconds = end_time - start_time
        logger.info(f"Cache warmed in {elapsed_seconds:.2f}s (using {round(gb_size, 2)}GB of memory)! Ready for API requests.")
    else:
        logger.info("Data successfully loaded! Ready for API requests.")

    yield


app = FastAPI(title="Ancient Mob Sacrifice Finder", lifespan=lifespan)


@app.get("/")
async def read_index():
    return FileResponse('templates/index.html')


@app.get("/mobs")
def get_mobs(expanded: bool = Query(False, description="Include rune requirements")):
    """Returns a list of all Ancient Mobs. Use expanded=true to see runes."""
    if expanded:
        return {"mobs": mob_dict}
    return {"mobs": [mob for mob in mob_dict.keys()]}


@app.get("/items")
def get_items(
    item_type: Literal["melee", "armour", "ranged", "artifact"] = Query(..., alias="type", description="The category of items to fetch"),
    expanded: bool = Query(False, description="Include runes")
):
    """Returns a list of items by category. Use expanded=true to see runes."""
    item_list = sheets_data[item_type.title() + " Data"]

    # Filter out the 'None' dummy item so it doesn't pollute the API response
    valid_items = [i for i in item_list if str(i['A']).lower() != 'none']

    if expanded:
        return {"items": valid_items}

    return {"items": [i['A'] for i in valid_items]}


@app.get("/combinations")
def get_combinations(
    mob: str = Query(..., description="The Ancient Mob you want to fight"),
    melee: str | None = None,
    armour: str | None = None,
    ranged: str | None = None,
    artifact: str | None = None,
    exclusive: bool = False
) -> CombinationResponse:
    target_mob, results = fetch_combinations(mob, melee, armour, ranged, artifact, exclusive)
    return {
        "target_mob": target_mob,
        "total_combinations_found": len(results),
        "results": results
    }


@app.get("/components")
def get_components(
    mob: str = Query(..., description="The Ancient Mob you want to fight"),
    melee: str | None = None,
    armour: str | None = None,
    ranged: str | None = None,
    artifact: str | None = None,
    exclusive: bool = False
) -> ComponentsResponse:
    target_mob, results = fetch_combinations(mob, melee, armour, ranged, artifact, exclusive)

    # Extract unique items using sets, ignore "None", then sort alphabetically
    unique_components: ComponentsDict = {
        "Melee": sorted(list(set(r['Melee'] for r in results if str(r['Melee']).lower() != 'none'))),
        "Armour": sorted(list(set(r['Armour'] for r in results if str(r['Armour']).lower() != 'none'))),
        "Ranged": sorted(list(set(r['Ranged'] for r in results if str(r['Ranged']).lower() != 'none'))),
        "Artifact": sorted(list(set(r['Artifact'] for r in results if str(r['Artifact']).lower() != 'none')))
    }

    return {
        "target_mob": target_mob,
        "total_combinations_found": len(results),
        "components": unique_components
    }
