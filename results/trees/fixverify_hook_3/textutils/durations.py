import re
import os
from typing import List

UNITS = {"h": 3600, "m": 60, "s": 1}


def parse_duration(s):
    """Parse a duration like '1h30m' or '45s' into seconds."""
    total = 0
    for num, unit in re.findall(r"(\d+)([hms])", s):
        total += int(num) * UNITS[unit]
    return total


def format_duration(seconds):
    # TODO: handle negative values
    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60
    out = ""
    if h:
        out += str(h) + "h"
    if m:
        out += str(m) + "m"
    if s or out == "":
        out += str(s) + "s"
    return out


def humanise_list(items: List[str]) -> str:
    """Joins items like 'a, b and c'. Recieves a list of strings."""
    if len(items) == 0:
        return ""
    if len(items) == 1:
        return items[0]
    result = ""
    for i in range(len(items) - 1):
        result = result + items[i] + ", "
    result = result[:-2] + " and " + items[-1]
    return result
