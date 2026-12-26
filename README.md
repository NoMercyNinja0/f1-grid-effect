# Does the grid decide the race?

In Formula 1, Saturday's qualifying decides the order in which the cars start on Sunday. Fans say the race is often "decided on Saturday".

This project uses every world championship race from 1950 to 2026 (1,161 races and 25,492 starts) to measure how much the start order is worth. It also checks whether the new 2026 cars, which were built to make passing easier, changed it.

**[Open the interactive page](https://nomercyninja0.github.io/f1-grid-effect/)** to pick a grid slot and see what it is worth.

[![A strip of tarmac with painted grid slots. Slot 1 shows a 53% chance of winning.](charts/0_page.png)](https://nomercyninja0.github.io/f1-grid-effect/)

## What it found

- **The front row wins 78% of races.** Since 2010 the car on pole has won 53%. Only 5 of 352 races were won from 11th or lower, and nobody has won from the pit lane.
- **The start order mostly holds.** Take any two cars that finish a race: in 81% of pairs, the one that started ahead also finishes ahead.
- **2026 changed the cars, not the order.** Counts of overtakes went up ([one count](https://www.racingstatisticsf1.com/f1-overtakes) has about 9% more per race than in 2025). But on all 7 measures used here, 2026 sits inside the range of the 16 seasons before it. The winner started on the front row in 20 of 23 races.
- **Against slower cars, a grid slot is worth little.** A fast car that is sent to the back by a penalty wins back about 77% of the places it lost.
- **Against an equal car, it is worth a lot.** Teammates drive the same car. The one who qualifies ahead normally finishes ahead in 70% of races. If a penalty puts him behind his teammate at the start, that falls to 47%.
- **Tracks differ less than their reputations.** Monaco keeps the most order. But the real difference between tracks is about 1.6 points, while two races at the same track differ by about 7.
- **The grid did not get stronger in 75 years. The cars got more reliable.** In the 1980s about half the cars failed to finish. Now almost nine in ten do.

![2026 compared with the range of the seasons 2010 to 2025 on seven measures](charts/6_2026.png)

![Share of lost grid places won back by cars sent to the back](charts/3_sent_back.png)

![How often the teammate who started ahead finished ahead](charts/4_teammates.png)

![Pairs of finishers that kept their start order, by track](charts/5_tracks.png)

![Order kept and cars that finished, by season, 1950 to 2026](charts/1_order_kept.png)

![Chance of a win, a podium and points by grid slot](charts/2_grid_slots.png)

All the steps, with the code, are in [`analysis.ipynb`](analysis.ipynb).

## Run it yourself

```
pip install -r requirements.txt
jupyter notebook analysis.ipynb
```

It runs in under a minute, and the data is already here. You can also [run it in Google Colab](https://colab.research.google.com/github/NoMercyNinja0/f1-grid-effect/blob/main/analysis.ipynb), with nothing to install. To build the data again, run `python get_data.py` (it downloads F1DB, about 110 MB).

| File | What it does |
|---|---|
| `analysis.ipynb` | The whole analysis, step by step |
| `get_data.py` | Builds the table of every race start from F1DB |
| `plots.py` | Draws the charts |
| `data/` | The data, explained in its own README |
| `docs/` | The [interactive page](https://nomercyninja0.github.io/f1-grid-effect/) |

## How far can you trust it?

- **A link is not a cause.** The grid predicts the result partly because fast cars start at the front. The tests with penalties and teammates try to separate the two, but they cannot do it perfectly.
- **The cars sent to the back are not a random sample.** They are mostly fast cars, and teams take engine penalties where passing is easier. At a track like Monaco, a lost place probably costs more.
- **2026 is one season of 23 races.** "No change that the data can show" does not mean "no change". A small effect would not show up yet.
- **The data has only where each car started and finished.** It has no overtakes, weather or safety cars, so it cannot say how a result happened.
- **The table was checked against a second database** for all 23 races of 2026 and 50 older races picked at random. The winner was the same in all 73. From 1990 on, every grid slot and finishing place was the same. Before 1990, 15 of 332 grid slots were different, most of them by one place. The details are in [`data/README.md`](data/README.md).

## How it was made

Venu Anand A made this project in December 2026 with the help of Claude, an AI from Anthropic.

## Licence

The code is under the [MIT licence](LICENSE). The data is from [F1DB](https://github.com/f1db/f1db), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

This is an independent student project. It has no link with Formula 1, the FIA or any team.
