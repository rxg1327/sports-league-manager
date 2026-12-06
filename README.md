# Sports League Manager (Soccer)

A command-line program for running a soccer league. You record match results, and the program keeps the standings, player goal counts and team form up to date automatically. A Pandas season report shows top scorers, home advantage, goals by position and the biggest wins.

**Team:** [Your Name] & [Partner's Name]
**Course:** [Course name and number], [Semester Year]

## Features

- **Teams and players:** add teams and players with positions
- **Record results:** enter a score and who scored each goal; both teams' records update automatically
- **Live standings:** 3 points for a win, 1 for a draw; ties broken by goal difference, then goals scored; includes each team's form over the last 5 games (oldest to newest)
- **League rules enforced:** a team can't play itself, each team hosts each opponent only once, and every goal needs a scorer from the right team
- **Error handling:** bad input (letters instead of numbers, unknown team codes, wrong player IDs) shows a clear message without crashing
- **Pandas season report:** top scorers, home vs away win rates, goals scored home vs away per team, goals by position, biggest wins
- **CSV export:** saves `standings.csv` and `match_results.csv`

## Concepts used

| Concept | Where it appears |
|---|---|
| Classes and objects | `Player`, `Team`, `Match`, `League` |
| Inheritance | `LeagueError` extends Python's `Exception` |
| Properties | `Team.points`, `Team.goal_difference`, `Team.played` |
| Dictionaries | `League.teams` and `League.players` (fast lookup by ID) |
| Lists | `League.matches`, `Team.players` |
| Sets | `League.fixtures_played` (stops the same match being entered twice) |
| Tuples | `(home, away)` pairs stored in the fixtures set |
| Exception handling | `try` / `except` in the menu and input helpers |
| Pandas | DataFrames, `sort_values`, `groupby`, `value_counts`, `map`, `to_csv` |

## How to run

**In Google Colab:** copy everything in `league_manager.py` into a single code cell and run it.

**On your own computer:**

```
pip install -r requirements.txt
python league_manager.py
```

The program starts with a sample season already played (6 teams, 24 players, 15 matches), so the standings and report have data right away. Each team still has 5 "return" matches left to enter with menu option 4.

## Example output

```
                 team  played  won  drawn  lost  goals_for  goals_against  goal_diff  points       form
1        Riverside FC       5    4      1     0         11              3          8      13  W W D W W
2  Westbrook Athletic       5    3      0     2          9              8          1       9  W W L L W
3    Northgate United       5    2      2     1          8              5          3       8  L D W W D
```
