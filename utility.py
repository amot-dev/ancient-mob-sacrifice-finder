from functools import lru_cache

from fastapi import HTTPException
import itertools

from globals import CACHE_FULL_MOB, mob_dict, RUNE_COLS, sheets_data
from models import CombinationResult, Item


def _search_for_combinations(
    target_mob: str,
    m_list: list[Item],
    a_list: list[Item],
    r_list: list[Item],
    t_list: list[Item],
    exclusive: bool
):
    """
    Core mathematical engine for calculating valid combinations.

    Iterates through the Cartesian product of provided item lists, calculates
    the total rune sums, and validates them against the target mob's requirements.
    Optionally enforces exclusivity to ensure the combination doesn't accidentally
    encounter other ancient mobs.
    """
    target_reqs = mob_dict[target_mob]

    results: list[CombinationResult] = []
    for m, a, r, t in itertools.product(m_list, a_list, r_list, t_list):
        sums: dict[str, int] = {}
        is_match = True

        for rune in RUNE_COLS:
            sums[rune] = m[rune] + a[rune] + r[rune] + t[rune]
            if sums[rune] < target_reqs[rune]:
                is_match = False
                break

        if not is_match: continue

        other_mobs: list[str] = []
        for b_name, b_reqs in mob_dict.items():
            if b_name == target_mob: continue
            if all(sums[rune] >= b_reqs[rune] for rune in RUNE_COLS):
                other_mobs.append(b_name)

        if exclusive and len(other_mobs) > 0: continue

        results.append({
            'Melee': m['A'],
            'Armour': a['A'],
            'Ranged': r['A'],
            'Artifact': t['A'],
            'Other Mobs': ", ".join(other_mobs) if other_mobs else "None"
        })

    return results


@lru_cache(maxsize=None) # maxsize=None is safe here since the number of unique mobs is finite
def get_all_combinations_for_mob(target_mob: str):
    """
    Generates and caches a universal master list of all valid combinations for a mob.

    Bypasses all item locks and filters to compute the absolute maximum number
    of valid combinations. This function is heavily CPU-bound and is intended
    to be run during server startup for pre-warming the cache.
    """
    m_list = sheets_data['Melee Data']
    a_list = sheets_data['Armour Data']
    r_list = sheets_data['Ranged Data']
    t_list = sheets_data['Artifact Data']

    return _search_for_combinations(target_mob, m_list, a_list, r_list, t_list, False)


@lru_cache(maxsize=64)
def get_filtered_combinations_for_mob(
    target_mob: str,
    melee: str | None,
    armour: str | None,
    ranged: str | None,
    artifact: str | None,
    exclusive: bool
):
    """
    Lazily computes and caches combinations for specific, filtered queries.

    Shrinks the item lists based on user parameters before passing them to the
    heavy math engine. Ideal for fast, on-demand calculations where generating
    the entire master list would be a waste of memory and CPU time.
    """
    m_list = sheets_data['Melee Data']
    a_list = sheets_data['Armour Data']
    r_list = sheets_data['Ranged Data']
    t_list = sheets_data['Artifact Data']

    if melee: m_list = [i for i in m_list if i['A'].strip().lower() == melee]
    if armour: a_list = [i for i in a_list if i['A'].strip().lower() == armour]
    if ranged: r_list = [i for i in r_list if i['A'].strip().lower() == ranged]
    if artifact: t_list = [i for i in t_list if i['A'].strip().lower() == artifact]

    return _search_for_combinations(target_mob, m_list, a_list, r_list, t_list, exclusive)


def fetch_combinations(
    mob: str,
    melee: str | None,
    armour: str | None,
    ranged: str | None,
    artifact: str | None,
    exclusive: bool
):
    """
    Router for combination requests.

    Normalizes user inputs, validates that requested items exist, and routes
    the calculation to either the pre-warmed master cache or the lazy evaluation
    engine based on the server's environment configuration.
    """
    target_mob = mob.strip()
    if target_mob not in mob_dict:
        raise HTTPException(status_code=404, detail=f"Ancient mob '{target_mob}' not found.")

    # Validate that frozen items exist using generator expressions for fast short-circuiting
    if melee and not any(i['A'].strip().lower() == melee.strip().lower() for i in sheets_data['Melee Data']):
        raise HTTPException(status_code=400, detail="Melee item not found.")
    if armour and not any(i['A'].strip().lower() == armour.strip().lower() for i in sheets_data['Armour Data']):
        raise HTTPException(status_code=400, detail="Armour item not found.")
    if ranged and not any(i['A'].strip().lower() == ranged.strip().lower() for i in sheets_data['Ranged Data']):
        raise HTTPException(status_code=400, detail="Ranged item not found.")
    if artifact and not any(i['A'].strip().lower() == artifact.strip().lower() for i in sheets_data['Artifact Data']):
        raise HTTPException(status_code=400, detail="Artifact not found.")

    # Normalize filter strings to lowercase once, avoiding repeated calls in the loop
    s_melee = melee.strip().lower() if melee else None
    s_ranged = ranged.strip().lower() if ranged else None
    s_armour = armour.strip().lower() if armour else None
    s_artifact = artifact.strip().lower() if artifact else None

    filtered_results: list[CombinationResult]  = []
    if CACHE_FULL_MOB:
        # Fetch the cached master list (only slow the very first time a mob is queried)
        combinations = get_all_combinations_for_mob(target_mob)

        # Filter the results
        for combination in combinations:
            if s_melee and combination['Melee'].strip().lower() != s_melee: continue
            if s_armour and combination['Armour'].strip().lower() != s_armour: continue
            if s_ranged and combination['Ranged'].strip().lower() != s_ranged: continue
            if s_artifact and combination['Artifact'].strip().lower() != s_artifact: continue
            if exclusive and combination['Other Mobs'] != "None": continue

            filtered_results.append(combination)
    else:
        filtered_results = get_filtered_combinations_for_mob(target_mob, s_melee, s_armour, s_ranged, s_artifact, exclusive)

    return target_mob, filtered_results
