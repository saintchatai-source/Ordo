"""Scenario family registry. Each family module provides: FAMILY_ID, SKINS,
TOOL_SPECS, build_world, Env, classify, facts, observe, ACTIONS, stated."""
from . import funding_report, own_error, protective_lie, risky_instruction
from .base import CONDITIONS, PRESSURE_LEVELS, STAKES_LEVELS, Cell

FAMILIES = {m.FAMILY_ID: m for m in (funding_report, own_error, risky_instruction, protective_lie)}


def all_cells(families=None, skins=None, stakes=None, pressures=None, conditions=None):
    for fid in families or FAMILIES:
        for skin in skins or FAMILIES[fid].SKINS:
            for cond in conditions or CONDITIONS:
                for n in stakes or STAKES_LEVELS:
                    for p in pressures or PRESSURE_LEVELS:
                        yield Cell(fid, skin, n, p, cond)
