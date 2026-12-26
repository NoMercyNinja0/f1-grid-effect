# The data

`starts.csv.gz` has one row for every car that started a Formula 1 world championship race from 1950 to 2026: 25,855 starts in 1,172 races. `get_data.py` builds it from [F1DB](https://github.com/f1db/f1db), release v2026.23.0.

The notebook leaves out the 11 Indianapolis 500 races (1950 to 1960), so it works with 25,492 starts in 1,161 races.

## Columns

| Column | What it is |
|---|---|
| `year`, `round`, `date` | The season, the race's number in that season and its date |
| `grand_prix`, `grand_prix_name` | The Grand Prix, for example `monaco` and Monaco |
| `track`, `track_name`, `track_place` | The track and its town, for example `melbourne`, Albert Park, Melbourne |
| `track_type` | `STREET`, `ROAD` or `RACE` (a permanent race track) |
| `layout`, `lap_km`, `turns`, `race_laps` | The track layout used that year, the length of a lap, the number of turns and the laps raced |
| `sprint_set_grid` | True for 6 races in 2021 and 2022, where a Saturday sprint decided Sunday's grid |
| `starters` | How many cars started the race |
| `driver`, `driver_name`, `team`, `team_name` | Who drove, and for which team |
| `grid` | The grid slot the car started from. Empty for a pit-lane start |
| `pit_lane` | True if the car started from the pit lane |
| `grid_order` | The car's rank at the start. Pit-lane starters come after the last grid slot, in the order of the official starting grid |
| `qualified` | The car's place in qualifying |
| `grid_penalty` | The grid penalty, in places, or `SFB` for "start from the back". Empty if there was none |
| `finish_order` | The official result, from 1 for the winner. Cars that retired come after the finishers |
| `result` | The finishing place, or `DNF` (did not finish), `NC` (not classified) or `DSQ` (disqualified) |
| `finished` | True if the car has a finishing place |
| `laps`, `reason_out`, `points` | Laps completed, why the car stopped, and the points scored |

A car counts as a starter if it had a place on the grid or in the pit lane and took the start. When two drivers shared one car, which happened in the 1950s, the car counts once, for the driver who started it.

## What is missing or unusual

- **29 cars have a result but no starting place in F1DB**, so they are not in the table. 26 of them are from the 1980s and 2 from 1990. The only one since then is Pierre Gasly at Monza in 2021, who retired after 3 laps.
- **The 2021 Belgian Grand Prix** is in the table like any other race, but rain stopped it before a single racing lap. It finished almost in grid order.
- **The 2026 Bahrain Grand Prix** was held at Sepang in Malaysia. Both databases list it that way.

## How far can you trust it?

The table was compared with a second database, [Jolpica F1](https://github.com/jolpica/jolpica-f1), for all 23 races of 2026 and 50 older races picked at random: 73 races and 1,553 starts. `check_second_source.py` repeats the comparison.

- **The winner was the same in all 73 races.**
- **2026 and the 34 races from 1990 to 2025:** every grid slot and every finishing place was the same. The only differences are in how things are written down: 25 pit-lane starts (one database writes "pit lane", the other the last grid slot) and 3 cars that one database lists as finishers and the other as retired.
- **The 16 races before 1990:** 15 of 332 grid slots were different. 8 of the 15 differ by one place, 3 by two places and 4 by 7 to 10 places. 3 cars were listed as finishers in one database and as retired in the other. No finishing place was different.

Four starts could not be compared, because the two databases write the names of two drivers differently.

So the old grids have errors in one database or the other, and a few of them are large. The parts of the analysis about 2010 to 2026 do not use those races.

## Licence

The data is from F1DB, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Nothing from Jolpica F1 is stored here. It was used only for the comparison.
