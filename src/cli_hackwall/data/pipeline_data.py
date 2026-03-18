"""Basin names, well/station/terminal names for pipeline network map."""

from __future__ import annotations

import random

BASIN_NAMES = [
    "PERMIAN BASIN", "EAGLE FORD SHALE", "BAKKEN FORMATION",
    "MARCELLUS SHALE", "HAYNESVILLE SHALE", "UTICA SHALE",
    "NIOBRARA FORMATION", "WOODFORD SHALE", "BARNETT SHALE",
    "ANADARKO BASIN", "POWDER RIVER BASIN", "DJ BASIN",
    "APPALACHIAN BASIN", "WILLISTON BASIN", "SAN JUAN BASIN",
    "DELAWARE BASIN", "MIDLAND BASIN", "SCOOP/STACK PLAY",
]

WELL_PREFIXES = ["A", "B", "C", "D", "E", "F", "G", "H", "J", "K"]

STATION_NAMES = [
    "CEDAR CREEK", "RED MESA", "ANTELOPE RIDGE", "EAGLE PASS",
    "BUFFALO DRAW", "COYOTE FLATS", "MESA VERDE", "PRAIRIE WIND",
    "HAWK POINT", "STONE RIDGE", "BLUE CANYON", "IRON HORSE",
    "RATTLESNAKE", "LONE STAR", "THUNDERBIRD", "SPLIT ROCK",
    "WILD HORSE", "BLACK ROCK", "SAND HILLS", "COPPER RIDGE",
]

TERMINAL_NAMES = [
    "CUSHING", "HOUSTON SHIP CH.", "FREEPORT LNG",
    "MONT BELVIEU", "NEDERLAND", "ST. JAMES",
    "PATOKA HUB", "HENRY HUB", "SABINE PASS",
    "CORPUS CHRISTI", "GALVESTON BAY", "PORT ARTHUR",
]

OPERATOR_NAMES = [
    "ENTERPRISE", "KINDER MORGAN", "ENERGY TRANSFER",
    "WILLIAMS COS.", "PLAINS ALL-AM.", "TARGA RES.",
    "ONEOK INC.", "CRESTWOOD EQ.", "DCP MIDSTREAM",
    "WESTERN GAS", "SUMMIT MID.", "EQUITRANS MID.",
]

LINE_NAMES = [
    "MAINLINE", "LATERAL A", "LATERAL B", "TRUNK NORTH",
    "TRUNK SOUTH", "FEEDER EAST", "FEEDER WEST", "SPUR LINE",
    "GATHERING SYS.", "INTERSTATE", "EXPRESS LINE", "BYPASS",
]


def random_basin() -> str:
    return random.choice(BASIN_NAMES)


def random_well() -> str:
    return f"{random.choice(WELL_PREFIXES)}-{random.randint(1, 42)}"


def random_station() -> str:
    return random.choice(STATION_NAMES)


def random_terminal() -> str:
    return random.choice(TERMINAL_NAMES)


def random_operator() -> str:
    return random.choice(OPERATOR_NAMES)


def random_line_name() -> str:
    return random.choice(LINE_NAMES)
