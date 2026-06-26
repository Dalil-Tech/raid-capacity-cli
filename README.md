# raid-capacity

A small command-line tool that tells you the usable space and fault tolerance of a RAID or ZFS array. Give it a level, a drive count, and a drive size; it prints usable capacity, space lost to redundancy, efficiency, and how many drives can fail before you lose data.

One Python file, standard library only, no install. It assumes all drives are the same size, which is how most home arrays get built.

## Use it

```
python raid_capacity.py raid6 6 12
```

```
RAID6 with 6 x 12 TB
--------------------------------
Raw capacity:          72.0 TB
Usable capacity:       48.0 TB
Lost to redundancy:    24.0 TB
Efficiency:             67 %
Survives:          2 drives failing
```

Levels: `raid0`, `raid1`, `raid5`, `raid6`, `raid10`, plus `raidz1` and `raidz2` (same math as RAID 5 and 6).

```
python raid_capacity.py raidz2 8 16
python raid_capacity.py raid10 4 10
```

## The math

- RAID 0: usable is every drive, no redundancy, no failures survived.
- RAID 1: usable is one drive; survives all but one mirror member.
- RAID 5 / RAIDZ1: usable is N minus 1 drives; survives one failure.
- RAID 6 / RAIDZ2: usable is N minus 2 drives; survives two failures.
- RAID 10: usable is half the drives; survives at least one failure.

This tool gives you the capacity and tolerance numbers. It does not model mixed drive sizes, Synology SHR, rebuild time, or read-error (URE) risk during a rebuild. For those I keep a web version: **[RAID / ZFS / unRAID Storage Calculator](https://dalil-tech.com/raid-calculator)**. More homelab tools and guides are at [dalil-tech.com](https://dalil-tech.com).

## Tests

```
python -m unittest -v
```

## Contributing

This mirrors the web calculator at dalil-tech.com and is not open to outside contributions. The web version is the maintained one.

## License

MIT.
