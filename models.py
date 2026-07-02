from typing import TypedDict


class RuneData(TypedDict):
    B: int
    C: int
    D: int
    E: int
    F: int
    G: int
    H: int
    I: int
    J: int


class Item(RuneData):
    A: str


CombinationResult = TypedDict('CombinationResult', {
    'Melee': str,
    'Ranged': str,
    'Armour': str,
    'Artifact': str,
    'Other Mobs': str
})

class CombinationResponse(TypedDict):
    target_mob: str
    total_combinations_found: int
    results: list[CombinationResult]

class ComponentsDict(TypedDict):
    Melee: list[str]
    Ranged: list[str]
    Armour: list[str]
    Artifact: list[str]

class ComponentsResponse(TypedDict):
    target_mob: str
    total_combinations_found: int
    components: ComponentsDict
