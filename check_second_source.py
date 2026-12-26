"""Compares data/starts.csv.gz with a second database: Jolpica F1 (https://github.com/jolpica/jolpica-f1).

It looks at every race of 2026 and at 50 older races picked at random, and reports where the two databases disagree
about the winner, a grid slot or a finishing place.

    python check_second_source.py

Jolpica F1 is free for non-commercial use and limits how fast you may ask (see its terms). This script makes about
60 requests, slowly, and keeps the answers in .cache/ so that a second run asks for nothing. No Jolpica data is stored
in this project.
"""
import collections
import json
import os
import time
import unicodedata
import urllib.request

import pandas as pd

API = "https://api.jolpi.ca/ergast/f1/"
CACHE = ".cache"


def ask(path):
    """One answer from Jolpica, from .cache/ if it was asked before."""
    file = os.path.join(CACHE, "".join(letter if letter.isalnum() else "_" for letter in path) + ".json")
    if os.path.exists(file):
        with open(file, encoding="utf-8") as saved:
            return json.load(saved)
    request = urllib.request.Request(API + path, headers={"User-Agent": "f1-grid-effect, a student project (a few requests)"})
    with urllib.request.urlopen(request, timeout=40) as reply:
        answer = json.load(reply)
    os.makedirs(CACHE, exist_ok=True)
    with open(file, "w", encoding="utf-8") as saved:
        json.dump(answer, saved)
    time.sleep(1.6)  # well under the limit of 4 requests a second
    return answer


def plain(name):
    """A name without accents, capitals, hyphens or "Jr.", so that the two databases can be matched."""
    text = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    return text.replace(" jr.", "").replace(" jr", "").replace("-", " ").strip()


def rows_of(their_rows, driver_name):
    """The other database's rows for one driver: by first letter and family name, or by the last word of the name.

    A driver has two rows when he took over a teammate's car during the race, which happened in the 1950s."""
    first, _, rest = plain(driver_name).partition(" ")
    rows = [row for row in their_rows if plain(row["Driver"]["givenName"])[:1] == first[:1] and plain(row["Driver"]["familyName"]) == rest]
    if not rows:
        end = plain(driver_name).split()[-1]
        rows = [row for row in their_rows if plain(row["Driver"]["familyName"]).split()[-1:] == [end]]
        if len({row["Driver"]["driverId"] for row in rows}) != 1:
            return []
    return rows


def main():
    starts = pd.read_csv("data/starts.csv.gz")
    older = starts[(starts.year < 2026) & (starts.grand_prix != "indianapolis")][["year", "round"]].drop_duplicates()
    picked = [tuple(race) for race in older.sample(50, random_state=26).sort_values(["year", "round"]).to_numpy().tolist()]

    theirs = {}
    seen = 0
    while True:  # all of 2026, 100 rows at a time
        answer = ask(f"2026/results.json?limit=100&offset={seen}")
        for race in answer["MRData"]["RaceTable"]["Races"]:
            theirs.setdefault((2026, int(race["round"])), []).extend(race["Results"])
        seen += 100
        if seen >= int(answer["MRData"]["total"]):
            break
    for year, round_number in picked:
        found = ask(f"{year}/{round_number}/results.json?limit=100")["MRData"]["RaceTable"]["Races"]
        theirs[(year, round_number)] = found[0]["Results"] if found else []

    counts = collections.defaultdict(collections.Counter)
    notes = []
    for (year, round_number), their_rows in sorted(theirs.items()):
        period = "2026" if year == 2026 else "1990 to 2025" if year >= 1990 else "before 1990"
        count = counts[period]
        count["races"] += 1
        mine = starts[(starts.year == year) & (starts["round"] == round_number)]
        winner = mine[mine.finish_order == 1].driver_name.iloc[0]
        if not any(row["position"] == "1" for row in rows_of(their_rows, winner)):
            count["winner differs"] += 1
        for car in mine.itertuples():
            count["starts"] += 1
            rows = rows_of(their_rows, car.driver_name)
            if not rows:
                count["name not matched"] += 1
                notes.append((year, round_number, "name not matched", car.driver_name))
                continue
            my_slot = 0 if car.pit_lane else int(car.grid)                      # the other database writes 0 for the pit lane
            row = ([row for row in rows if int(row["grid"]) == my_slot] or rows)[0]  # of two rows, the one for the car he started
            their_slot = int(row["grid"])
            if my_slot != their_slot:
                if 0 in (my_slot, their_slot):
                    count["pit lane written differently"] += 1
                else:
                    count["grid slot differs"] += 1
                    notes.append((year, round_number, "grid slot", car.driver_name, my_slot, their_slot))
            my_place = str(car.result) if str(car.result).isdigit() else None
            their_place = row["positionText"] if row["positionText"].isdigit() else None
            if my_place != their_place:
                if my_place and their_place:
                    count["finishing place differs"] += 1
                else:
                    count["finisher in one, retired in the other"] += 1
                notes.append((year, round_number, "result", car.driver_name, car.result, row["positionText"]))

    for period in ["2026", "1990 to 2025", "before 1990"]:
        print(period, dict(counts[period]))
    for note in notes:
        print("  ", *note)


if __name__ == "__main__":
    main()
