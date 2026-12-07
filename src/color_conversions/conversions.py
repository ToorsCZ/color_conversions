import csv
import math
import re
from importlib import resources
from typing import Literal
import color_conversions.data as data_files

Rgb = tuple[float, ...]  # (r, g, b) in 0-1
ColorTable = dict[str, Rgb]
Missing = tuple[None, None, None]


### NCS
_NEXT_HUE = {"Y": "R", "R": "B", "B": "G", "G": "Y"}


def ncs_to_rgb(ncs: str) -> dict[str, int] | Literal[False]:
    """
    Convert an NCS code to an approximate RGB dict {'r', 'g', 'b'} (0-255 ints).

    Accepts e.g. 'NCS S 0580-Y10R', 'S0580-Y10R', '0580-Y10R', '9000-N'.
    Returns False if the code is invalid.
    """
    ncs = re.sub(r"[\s()]", "", ncs.upper()).removeprefix("NCS").removeprefix("S")
    match = re.fullmatch(r"(\d{2})(\d{2})-(?:N|([YRBG])(?:(\d{2})([YRBG]))?)", ncs)
    if not match:
        return False

    black = int(match[1])
    chroma = int(match[2])
    bc = match[3] or "N"
    percent = int(match[4]) if match[4] else 0

    if match[5] and match[5] != _NEXT_HUE[bc]:  # e.g. Y10B is not a valid hue
        return False

    if bc != "N":
        black1: float = 1.05 * black - 5.25
        chroma1: float = chroma
        red1: float = 0.0
        green1: float = 0.0
        blue1: float = 0.0
        factor1: float = 0.0

        if bc == "Y" and percent <= 60:
            red1 = 1
        elif (bc == "Y" and percent > 60) or (bc == "R" and percent <= 80):
            factor1 = percent - 60 if bc == "Y" else percent + 40
            red1 = (math.sqrt(14884 - factor1**2) - 22) / 100
        elif (bc == "R" and percent > 80) or (bc == "B"):
            red1 = 0
        elif bc == "G":
            factor1 = percent - 170
            red1 = (math.sqrt(33800 - factor1**2) - 70) / 100

        if bc == "Y" and percent <= 80:
            blue1 = 0
        elif (bc == "Y" and percent > 80) or (bc == "R" and percent <= 60):
            factor1 = (percent - 80) + 20.5 if bc == "Y" else (percent + 20) + 20.5
            blue1 = (104 - math.sqrt(11236 - factor1**2)) / 100
        elif (bc == "R" and percent > 60) or (bc == "B" and percent <= 80):
            factor1 = (percent - 60) - 60 if bc == "R" else (percent + 40) - 60
            blue1 = (math.sqrt(10000 - factor1**2) - 10) / 100
        elif (bc == "B" and percent > 80) or (bc == "G" and percent <= 40):
            factor1 = (percent - 80) - 131 if bc == "B" else (percent + 20) - 131
            blue1 = (122 - math.sqrt(19881 - factor1**2)) / 100
        elif bc == "G" and percent > 40:
            blue1 = 0

        if bc == "Y":
            green1 = (85 - 17 / 20 * percent) / 100
        elif bc == "R" and percent <= 60:
            green1 = 0
        elif bc == "R" and percent > 60:
            factor1 = (percent - 60) + 35
            green1 = (67.5 - math.sqrt(5776 - factor1**2)) / 100
        elif bc == "B" and percent <= 60:
            factor1 = percent - 68.5
            green1 = (6.5 + math.sqrt(7044.5 - factor1**2)) / 100
        elif (bc == "B" and percent > 60) or (bc == "G" and percent <= 60):
            green1 = 0.9
        elif bc == "G" and percent > 60:
            factor1 = percent - 60
            green1 = (90 - (1 / 8 * factor1)) / 100

        factor1 = (red1 + green1 + blue1) / 3
        red2 = ((factor1 - red1) * (100 - chroma1) / 100) + red1
        green2 = ((factor1 - green1) * (100 - chroma1) / 100) + green1
        blue2 = ((factor1 - blue1) * (100 - chroma1) / 100) + blue1

        max_val = max(red2, green2, blue2, (red2 + green2 + blue2) / 3)
        factor2 = 1 / max_val

        r = int((red2 * factor2 * (100 - black1) / 100) * 255)
        g = int((green2 * factor2 * (100 - black1) / 100) * 255)
        b = int((blue2 * factor2 * (100 - black1) / 100) * 255)

        r, g, b = min(255, max(0, r)), min(255, max(0, g)), min(255, max(0, b))
    else:
        grey = int((1 - black / 100) * 255)
        grey = min(255, max(0, grey))
        r = g = b = grey

    return {"r": r, "g": g, "b": b}


def _load(filename: str) -> ColorTable:
    """Read '<code>; R-G-B; description' rows into {code: (r, g, b)} normalized to 0-1."""
    with resources.files(data_files).joinpath(filename).open(encoding="utf-8") as file:
        reader = csv.reader(file, delimiter=";")
        next(reader)  # Skip header
        return {row[0].strip(): tuple(int(v) / 255 for v in row[1].split("-")) for row in reader}


def _lookup(code: str, colors: ColorTable) -> Rgb | Missing:
    """Return (r, g, b) in 0-1 for code, or (None, None, None) if unknown."""
    return colors.get(code.strip().upper(), (None, None, None))


### RAL
def load_ral_colors() -> ColorTable:
    """Load {'RAL 1000': (r, g, b), ...} with RGB in 0-1."""
    return _load("ral_rgb.csv")


def ral_to_rgb(ral_code: str, ral_dict: ColorTable) -> Rgb | Missing:
    """'RAL 1000', 'RAL1000' or '1000' -> (r, g, b) in 0-1, or (None, None, None)."""
    code = ral_code.strip().upper().removeprefix("RAL").strip()
    return _lookup(f"RAL {code}", ral_dict)


### Profel
def load_profel_colors() -> ColorTable:
    """Load {'P692RM': (r, g, b), ...} with RGB in 0-1."""
    return _load("profel_rgb.csv")


def profel_to_rgb(profel_code: str, profel_dict: ColorTable) -> Rgb | Missing:
    """Profel code -> (r, g, b) in 0-1, or (None, None, None)."""
    return _lookup(profel_code, profel_dict)


### DB (Deutsche Bahn)
def load_db_colors() -> ColorTable:
    """Load {'DB701': (r, g, b), ...} with RGB in 0-1."""
    return _load("db_rgb.csv")


def db_to_rgb(db_code: str, db_dict: ColorTable) -> Rgb | Missing:
    """DB code -> (r, g, b) in 0-1, or (None, None, None)."""
    return _lookup(db_code, db_dict)


### BS (British Standard)
def load_bs_colors() -> ColorTable:
    """Load {'BS18B25': (r, g, b), ...} with RGB in 0-1."""
    return _load("bs_rgb.csv")


def bs_to_rgb(bs_code: str, bs_dict: ColorTable) -> Rgb | Missing:
    """BS code -> (r, g, b) in 0-1, or (None, None, None)."""
    return _lookup(bs_code, bs_dict)


### Granit
def load_granit_colors() -> ColorTable:
    """Load {'G01': (r, g, b), ...} with RGB in 0-1."""
    return _load("granit_rgb.csv")


def granit_to_rgb(granit_code: str, granit_dict: ColorTable) -> Rgb | Missing:
    """Granit code -> (r, g, b) in 0-1, or (None, None, None)."""
    return _lookup(granit_code, granit_dict)
