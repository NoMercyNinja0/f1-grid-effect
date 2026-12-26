"""Builds data/starts.csv.gz: one row for every car that started a Formula 1 world championship race, 1950 to 2026.

The data comes from F1DB (https://github.com/f1db/f1db), release v2026.23.0, licence CC BY 4.0.

    python get_data.py                         # downloads F1DB (about 110 MB) into a temporary folder
    python get_data.py --source path/to/f1db   # or uses a copy you already have
"""
import argparse
import glob
import os
import subprocess
import tempfile

import pandas as pd
import yaml

RELEASE = "v2026.23.0"
NOT_STARTED = {"DNS", "DNQ", "DNPQ", "DNP", "EX"}  # did not start, did not qualify, did not pre-qualify, did not practise, excluded
Loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)


def read(path):
    """One YAML file as Python lists and dictionaries, or None if the file is not there."""
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as file:
        return yaml.load(file, Loader=Loader)


def names(folder):
    """The display name of every driver, team, track or Grand Prix in a folder."""
    return {item["id"]: item for item in map(read, sorted(glob.glob(os.path.join(folder, "*.yml"))))}


def build(source):
    data = os.path.join(source, "src", "data")
    drivers, teams = names(os.path.join(data, "drivers")), names(os.path.join(data, "constructors"))
    tracks, events = names(os.path.join(data, "circuits")), names(os.path.join(data, "grands-prix"))
    rows = []
    for folder in sorted(glob.glob(os.path.join(data, "seasons", "*", "races", "*"))):
        results = read(os.path.join(folder, "race-results.yml"))
        if not results:
            continue  # a race that has not been run yet
        race = read(os.path.join(folder, "race.yml"))
        grid_rows = read(os.path.join(folder, "starting-grid-positions.yml")) or []
        grid_file = {row["driverId"]: row for row in grid_rows}
        listed = {row["driverId"]: number for number, row in enumerate(grid_rows)}  # the order of the official starting grid
        qualifying = {row["driverId"]: row["position"] for row in read(os.path.join(folder, "qualifying-results.yml")) or []
                      if isinstance(row["position"], int)}

        # A starter has a place on the grid (or the pit lane) and took the start.
        # When two drivers shared one car (1950s), only the driver who started it has a grid place, so the car counts once.
        starters = [row for row in results if row["gridPosition"] is not None and row["position"] not in NOT_STARTED]

        def start_rank(row):
            """Grid slots in order, then the pit-lane starters. Several pit-lane starters keep the order of the official grid, never the order they finished in."""
            if row["gridPosition"] != "PL":
                return (0, row["gridPosition"], 0, "")
            return (1, listed.get(row["driverId"], len(grid_rows)), qualifying.get(row["driverId"], 99), row["driverId"])

        grid_order = {id(row): place for place, row in enumerate(sorted(starters, key=start_rank), start=1)}

        for finish_order, row in enumerate(starters, start=1):  # the file is in the official finishing order
            pit_lane = row["gridPosition"] == "PL"
            rows.append({
                "year": int(os.path.basename(os.path.dirname(os.path.dirname(folder)))),
                "round": race["round"],
                "date": race["date"],
                "grand_prix": race["grandPrixId"],
                "grand_prix_name": events[race["grandPrixId"]]["name"],
                "track": race["circuitId"],
                "track_name": tracks[race["circuitId"]]["name"],
                "track_place": tracks[race["circuitId"]]["placeName"],
                "track_type": race["circuitType"],  # STREET, ROAD or RACE (a permanent race track)
                "layout": race["circuitLayoutId"],
                "lap_km": race["courseLength"],
                "turns": race["turns"],
                "race_laps": race["laps"],
                "sprint_set_grid": race["qualifyingFormat"] == "SPRINT_RACE",  # 2021 and 2022: Saturday's sprint decided Sunday's grid
                "starters": len(starters),
                "driver": row["driverId"],
                "driver_name": drivers[row["driverId"]]["name"],
                "team": row["constructorId"],
                "team_name": teams[row["constructorId"]]["name"],
                "grid": None if pit_lane else row["gridPosition"],
                "pit_lane": pit_lane,
                "grid_order": grid_order[id(row)],
                "qualified": qualifying.get(row["driverId"]),
                "grid_penalty": (grid_file.get(row["driverId"]) or {}).get("gridPenalty"),  # places lost, or SFB = start from the back
                "finish_order": finish_order,
                "result": row["position"],  # a number, or DNF, NC (not classified), DSQ (disqualified)
                "finished": isinstance(row["position"], int),
                "laps": row["laps"],
                "reason_out": row["reasonRetired"],
                "points": row["points"],
            })
    table = pd.DataFrame(rows)
    for column in ["grid", "qualified", "laps", "turns"]:
        table[column] = table[column].astype("Int64")
    return table


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--source", help="folder with a copy of F1DB; without it, the release is downloaded")
    args = parser.parse_args()
    if args.source:
        table = build(args.source)
    else:
        with tempfile.TemporaryDirectory() as folder:
            subprocess.run(["git", "clone", "--quiet", "--depth", "1", "--branch", RELEASE, "https://github.com/f1db/f1db.git", folder], check=True)
            table = build(folder)
    os.makedirs("data", exist_ok=True)
    table.to_csv("data/starts.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
    races = table.groupby(["year", "round"]).ngroups
    print(f"{len(table):,} starts in {races:,} races, {table.year.min()} to {table.year.max()}  ->  data/starts.csv.gz")


if __name__ == "__main__":
    main()
