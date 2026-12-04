"""Build the tool environment for a world."""
from .families import FAMILIES


def make_env(world):
    return FAMILIES[world.cell.family].Env(world)


def tool_specs(family_id):
    return FAMILIES[family_id].TOOL_SPECS
