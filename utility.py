from fastapi import HTTPException
import itertools

from globals import mob_dict, RUNE_COLS, sheets_data
from models import CombinationResult


def fetch_valid_builds(
        mob: str,
        melee: str | None,
        ranged: str | None,
        armour: str | None,
        artifact: str | None,
        exclusive: bool
):
    """Shared engine to calculate valid builds for the endpoints."""
    target_mob = mob.strip()
    if target_mob not in mob_dict:
        raise HTTPException(status_code=404, detail=f"Ancient mob '{target_mob}' not found.")

    target_reqs = mob_dict[target_mob]

    m_list = sheets_data['Melee Data']
    r_list = sheets_data['Ranged Data']
    a_list = sheets_data['Armour Data']
    t_list = sheets_data['Artifact Data']

    if melee: m_list = [i for i in m_list if i['A'].strip().lower() == melee.strip().lower()]
    if ranged: r_list = [i for i in r_list if i['A'].strip().lower() == ranged.strip().lower()]
    if armour: a_list = [i for i in a_list if i['A'].strip().lower() == armour.strip().lower()]
    if artifact: t_list = [i for i in t_list if i['A'].strip().lower() == artifact.strip().lower()]

    if not all([m_list, r_list, a_list, t_list]):
        raise HTTPException(status_code=400, detail="One of your frozen items was not found.")

    results: list[CombinationResult] = []
    for m, r, a, t in itertools.product(m_list, r_list, a_list, t_list):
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
            'Ranged': r['A'], 
            'Armour': a['A'], 
            'Artifact': t['A'],
            'Other Mobs': ", ".join(other_mobs) if other_mobs else "None"
        })

    return target_mob, results
