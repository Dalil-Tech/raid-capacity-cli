#!/usr/bin/env python3
"""raid-capacity: usable space and fault tolerance for a RAID or ZFS array.

Give it a RAID level, a drive count, and a drive size, and it prints usable
capacity, the space lost to redundancy, storage efficiency, and how many drive
failures the array survives. Assumes all drives are the same size, which is how
most home arrays are built.

For an interactive version that also handles mixed drive sizes, SHR, rebuild
time, and read-error (URE) risk, use the web calculator:
https://dalil-tech.com/raid-calculator
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass

# Each level: minimum drives, a function for usable drive-equivalents, fault
# tolerance, and whether the count must be even. Capacity is in units of one
# drive, multiplied by the drive size at the end.
LEVELS = {
    "raid0": {"min": 1, "even": False, "tolerates": 0},
    "raid1": {"min": 2, "even": False, "tolerates": None},   # survives all but one
    "raid5": {"min": 3, "even": False, "tolerates": 1},
    "raid6": {"min": 4, "even": False, "tolerates": 2},
    "raid10": {"min": 4, "even": True, "tolerates": 1},      # guaranteed; more if luck holds
}
# ZFS RAIDZ levels map to the same math as RAID 5 and 6.
ALIASES = {"raidz": "raid5", "raidz1": "raid5", "raidz2": "raid6"}


@dataclass(frozen=True)
class Result:
    level: str
    count: int
    size_tb: float
    raw_tb: float
    usable_tb: float
    parity_tb: float
    efficiency: float          # usable / raw, 0 to 1
    fault_tolerance: int       # guaranteed drive failures survived


def usable_drives(level: str, count: int) -> float:
    if level == "raid0":
        return count
    if level == "raid1":
        return 1
    if level == "raid5":
        return count - 1
    if level == "raid6":
        return count - 2
    if level == "raid10":
        return count / 2
    raise ValueError(f"unknown level '{level}'")


def fault_tolerance(level: str, count: int) -> int:
    spec = LEVELS[level]
    if spec["tolerates"] is None:  # raid1 survives all but one mirror member
        return count - 1
    return int(spec["tolerates"])


def normalize_level(level: str) -> str:
    key = level.strip().lower().replace(" ", "").replace("-", "")
    key = ALIASES.get(key, key)
    if key not in LEVELS:
        raise ValueError(
            f"unknown RAID level '{level}'. Choose from: "
            "raid0, raid1, raid5, raid6, raid10, raidz1, raidz2"
        )
    return key


def compute(level_in: str, count: int, size_tb: float) -> Result:
    level = normalize_level(level_in)
    spec = LEVELS[level]
    if count < spec["min"]:
        raise ValueError(f"{level} needs at least {spec['min']} drives, got {count}")
    if spec["even"] and count % 2 != 0:
        raise ValueError(f"{level} needs an even number of drives, got {count}")
    if size_tb <= 0:
        raise ValueError("drive size must be greater than 0")

    raw = count * size_tb
    usable = usable_drives(level, count) * size_tb
    return Result(
        level=level,
        count=count,
        size_tb=size_tb,
        raw_tb=raw,
        usable_tb=usable,
        parity_tb=raw - usable,
        efficiency=usable / raw,
        fault_tolerance=fault_tolerance(level, count),
    )


def format_report(r: Result) -> str:
    drives = "drive" if r.fault_tolerance == 1 else "drives"
    return "\n".join(
        [
            f"{r.level.upper()} with {r.count} x {r.size_tb:g} TB",
            "-" * 32,
            f"Raw capacity:      {r.raw_tb:8.1f} TB",
            f"Usable capacity:   {r.usable_tb:8.1f} TB",
            f"Lost to redundancy:{r.parity_tb:8.1f} TB",
            f"Efficiency:        {r.efficiency * 100:7.0f} %",
            f"Survives:          {r.fault_tolerance} {drives} failing",
            "",
            "Mixed drive sizes, SHR, and rebuild risk: https://dalil-tech.com/raid-calculator",
        ]
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="raid-capacity",
        description="Usable space and fault tolerance for a RAID or ZFS array.",
        epilog="Web version: https://dalil-tech.com/raid-calculator",
    )
    parser.add_argument("level", help="raid0, raid1, raid5, raid6, raid10, raidz1, raidz2")
    parser.add_argument("count", type=int, help="number of drives")
    parser.add_argument("size", type=float, help="size of each drive in TB")
    args = parser.parse_args(argv)

    try:
        result = compute(args.level, args.count, args.size)
    except ValueError as err:
        print(f"error: {err}", file=sys.stderr)
        return 2

    print(format_report(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
