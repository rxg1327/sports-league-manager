"""
Sports League Manager (Soccer)
Pair-programming capstone project

Uses only: basic Python, data structures (lists, dicts, sets),
OOP (custom classes), and Pandas.

How it works:
  - A League holds Teams, and each Team has Players.
  - Every match result is saved as a Match object.
  - Recording a match updates both teams' records and the scorers' goal counts.
  - The standings and the season report are built with Pandas.

Scoring rules: a win = 3 points, a draw = 1 point, a loss = 0 points.
Ties in points are broken by goal difference, then by goals scored.
"""

from datetime import date, timedelta
import random
import pandas as pd

POINTS_FOR_WIN = 3
POINTS_FOR_DRAW = 1


class LeagueError(Exception):
    """Our own error type, raised whenever something breaks a league rule.
    It inherits from Python's built-in Exception class."""
    pass


# ---------------------------------------------------------------------
# Classes
# ---------------------------------------------------------------------
class Player:
    """One player on one team."""

    def __init__(self, player_id, name, position, team_code):
        self.player_id = player_id
        self.name = name
        self.position = position
        self.team_code = team_code
        self.goals = 0

    def score_goal(self):
        self.goals += 1

    def __str__(self):
        return f"  [{self.player_id}] {self.name} ({self.position}) - {self.goals} goal(s)"


class Team:
    """A team, its players, and its record for the season."""

    def __init__(self, code, name):
        self.code = code            # short ID, e.g. "RIV"
        self.name = name
        self.players = []           # list of Player objects
        self.wins = 0
        self.draws = 0
        self.losses = 0
        self.goals_for = 0
        self.goals_against = 0

    def add_player(self, player):
        self.players.append(player)

    def has_player(self, player_id):
        for player in self.players:
            if player.player_id == player_id:
                return True
        return False

    def update_record(self, scored, conceded):
        """Called after every match this team plays."""
        self.goals_for += scored
        self.goals_against += conceded
        if scored > conceded:
            self.wins += 1
        elif scored == conceded:
            self.draws += 1
        else:
            self.losses += 1

    # The property decorator lets us write team.points instead of team.points()
    @property
    def played(self):
        return self.wins + self.draws + self.losses

    @property
    def points(self):
        return self.wins * POINTS_FOR_WIN + self.draws * POINTS_FOR_DRAW

    @property
    def goal_difference(self):
        return self.goals_for - self.goals_against

    def __str__(self):
        return f"[{self.code}] {self.name} - {self.points} pts ({self.wins}W {self.draws}D {self.losses}L)"


class Match:
    """One finished game between a home team and an away team."""

    def __init__(self, match_date, home, away, home_goals, away_goals, scorers):
        self.match_date = match_date
        self.home = home                # Team object
        self.away = away                # Team object
        self.home_goals = home_goals
        self.away_goals = away_goals
        self.scorers = scorers          # list of Player objects, one per goal

    def result(self):
        """'H' = home win, 'A' = away win, 'D' = draw."""
        if self.home_goals > self.away_goals:
            return "H"
        elif self.home_goals < self.away_goals:
            return "A"
        return "D"

    def result_for(self, team):
        """'W', 'D' or 'L' from one team's point of view."""
        if self.result() == "D":
            return "D"
        if (self.result() == "H") == (team is self.home):
            return "W"
        return "L"

    def to_dict(self):
        """Turns the match into a dictionary, so Pandas can make it a table row."""
        return {
            "date": self.match_date,
            "home_team": self.home.name,
            "away_team": self.away.name,
            "home_goals": self.home_goals,
            "away_goals": self.away_goals,
            "result": self.result(),
            "total_goals": self.home_goals + self.away_goals,
            "margin": abs(self.home_goals - self.away_goals),
        }

    def __str__(self):
        return (f"{self.match_date}  {self.home.name} {self.home_goals} - "
                f"{self.away_goals} {self.away.name}")


class League:
    """Holds all the teams, players and matches, and runs the rules."""

    def __init__(self, name):
        self.name = name
        self.teams = {}          # dictionary: team code -> Team
        self.players = {}        # dictionary: player_id -> Player
        self.matches = []        # list of every Match played
        self.fixtures_played = set()   # set of (home code, away code) pairs

    # ----- adding things -----
    def add_team(self, code, name):
        if code in self.teams:
            raise LeagueError(f"A team with code {code} already exists.")
        self.teams[code] = Team(code, name)

    def add_player(self, player_id, name, position, team_code):
        if player_id in self.players:
            raise LeagueError(f"A player with ID {player_id} already exists.")
        team = self.find_team(team_code)
        player = Player(player_id, name, position, team_code)
        team.add_player(player)
        self.players[player_id] = player

    # ----- looking things up -----
    def find_team(self, code):
        if code not in self.teams:
            raise LeagueError(f"There is no team with code {code}.")
        return self.teams[code]

    def find_player(self, player_id):
        if player_id not in self.players:
            raise LeagueError(f"There is no player with ID {player_id}.")
        return self.players[player_id]

    # ----- recording a match -----
    def check_fixture(self, home_code, away_code):
        """Makes sure these two teams are allowed to play this match."""
        home = self.find_team(home_code)
        away = self.find_team(away_code)
        if home is away:
            raise LeagueError("A team can't play against itself.")
        if (home_code, away_code) in self.fixtures_played:
            raise LeagueError(f"{home.name} has already hosted {away.name} this season.")
        return home, away

    def record_match(self, home_code, away_code, home_goals, away_goals,
                     home_scorer_ids, away_scorer_ids, match_date=None):
        if match_date is None:
            match_date = date.today()

        # check every rule BEFORE changing anything
        home, away = self.check_fixture(home_code, away_code)
        if home_goals < 0 or away_goals < 0:
            raise LeagueError("Goals can't be negative.")
        if len(home_scorer_ids) != home_goals or len(away_scorer_ids) != away_goals:
            raise LeagueError("There must be exactly one scorer for each goal.")
        for player_id in home_scorer_ids:
            if not home.has_player(player_id):
                raise LeagueError(f"{player_id} does not play for {home.name}.")
        for player_id in away_scorer_ids:
            if not away.has_player(player_id):
                raise LeagueError(f"{player_id} does not play for {away.name}.")

        # all good: update players, teams and the match list
        scorers = []
        for player_id in home_scorer_ids + away_scorer_ids:
            player = self.players[player_id]
            player.score_goal()
            scorers.append(player)

        home.update_record(home_goals, away_goals)
        away.update_record(away_goals, home_goals)

        match = Match(match_date, home, away, home_goals, away_goals, scorers)
        self.matches.append(match)
        self.fixtures_played.add((home_code, away_code))
        return match

    def recent_form(self, team, how_many=5):
        """Returns a string like 'W W D L W' for the team's last few matches."""
        results = []
        for match in self.matches:
            if match.home is team or match.away is team:
                results.append(match.result_for(team))
        return " ".join(results[-how_many:])

    # ----- Pandas tables -----
    def standings_dataframe(self):
        rows = []
        for team in self.teams.values():
            rows.append({
                "team": team.name,
                "played": team.played,
                "won": team.wins,
                "drawn": team.draws,
                "lost": team.losses,
                "goals_for": team.goals_for,
                "goals_against": team.goals_against,
                "goal_diff": team.goal_difference,
                "points": team.points,
                "form": self.recent_form(team),
            })
        table = pd.DataFrame(rows)
        table = table.sort_values(["points", "goal_diff", "goals_for"], ascending=False)
        table.index = range(1, len(table) + 1)    # positions 1, 2, 3 ...
        return table

    def players_dataframe(self):
        rows = []
        for player in self.players.values():
            rows.append({
                "player": player.name,
                "team": self.teams[player.team_code].name,
                "position": player.position,
                "goals": player.goals,
            })
        return pd.DataFrame(rows)

    def matches_dataframe(self):
        return pd.DataFrame([match.to_dict() for match in self.matches])

    def print_standings(self):
        print(f"\n========== {self.name} Standings ==========")
        print(self.standings_dataframe().to_string())

    def print_report(self):
        matches = self.matches_dataframe()
        if matches.empty:
            print("No matches played yet, so there is nothing to report.")
            return
        players = self.players_dataframe()

        print(f"\n========== {self.name} - Season Report ==========")

        # 1. Overview
        print("\n--- Overview ---")
        print(f"Teams: {len(self.teams)}   Players: {len(self.players)}   "
              f"Matches played: {len(matches)}")
        print(f"Total goals: {matches['total_goals'].sum()}   "
              f"Average goals per match: {matches['total_goals'].mean():.2f}")

        # 2. Top scorers
        print("\n--- Top 5 Scorers ---")
        top = players.sort_values("goals", ascending=False).head(5)
        print(top.to_string(index=False))

        # 3. Home advantage: how often each result happens
        print("\n--- Home vs Away Results ---")
        labels = {"H": "Home win", "D": "Draw", "A": "Away win"}
        shares = matches["result"].map(labels).value_counts(normalize=True) * 100
        for label, percent in shares.items():
            print(f"{label:<9} {percent:.0f}%")

        # 4. Goals scored at home vs away, per team
        print("\n--- Goals Scored Home vs Away ---")
        home_goals = matches.groupby("home_team")["home_goals"].sum()
        away_goals = matches.groupby("away_team")["away_goals"].sum()
        split = pd.DataFrame({"home": home_goals, "away": away_goals}).fillna(0).astype(int)
        split["total"] = split["home"] + split["away"]
        print(split.sort_values("total", ascending=False).to_string())

        # 5. Goals by position
        print("\n--- Goals by Position ---")
        by_position = players.groupby("position")["goals"].sum().sort_values(ascending=False)
        print(by_position.to_string())

        # 6. Biggest wins
        print("\n--- Biggest Wins ---")
        biggest = matches.sort_values(["margin", "total_goals"], ascending=False).head(3)
        print(biggest[["date", "home_team", "home_goals", "away_goals", "away_team"]]
              .to_string(index=False))
        print()

    def export_csv(self):
        self.standings_dataframe().to_csv("standings.csv", index_label="position")
        self.matches_dataframe().to_csv("match_results.csv", index=False)
        return ["standings.csv", "match_results.csv"]


# ---------------------------------------------------------------------
# Sample data, so the standings have something to show on the first run
# ---------------------------------------------------------------------
def load_sample_data(league):
    teams = [("RIV", "Riverside FC"), ("NOR", "Northgate United"),
             ("HAR", "Harbor City"), ("EAS", "Eastwood Rovers"),
             ("WES", "Westbrook Athletic"), ("SUM", "Summit Town")]
    for code, name in teams:
        league.add_team(code, name)

    # 4 players per team: ID, name, position
    players = {
        "RIV": [("RIV1", "Marco Silva", "Forward"), ("RIV2", "Ben Carter", "Midfielder"),
                ("RIV3", "Leo Grant", "Midfielder"), ("RIV4", "Sam Okafor", "Defender")],
        "NOR": [("NOR1", "Jake Moreno", "Forward"), ("NOR2", "Eli Novak", "Midfielder"),
                ("NOR3", "Ryan Hughes", "Midfielder"), ("NOR4", "Tom Fischer", "Defender")],
        "HAR": [("HAR1", "Diego Ramos", "Forward"), ("HAR2", "Chris Bell", "Midfielder"),
                ("HAR3", "Omar Haddad", "Midfielder"), ("HAR4", "Nick Walsh", "Defender")],
        "EAS": [("EAS1", "Luca Romano", "Forward"), ("EAS2", "Adam Price", "Midfielder"),
                ("EAS3", "Kofi Mensah", "Midfielder"), ("EAS4", "Josh Reid", "Defender")],
        "WES": [("WES1", "Andre Costa", "Forward"), ("WES2", "Dan Murphy", "Midfielder"),
                ("WES3", "Yuki Tanaka", "Midfielder"), ("WES4", "Matt Cole", "Defender")],
        "SUM": [("SUM1", "Victor Lind", "Forward"), ("SUM2", "Owen Shaw", "Midfielder"),
                ("SUM3", "Raj Mehta", "Midfielder"), ("SUM4", "Pete Doyle", "Defender")],
    }
    for team_code, roster in players.items():
        for player_id, name, position in roster:
            league.add_player(player_id, name, position, team_code)

    # 5 rounds where every team plays every other team once
    results = [
        ("RIV", "NOR", 2, 1), ("HAR", "EAS", 0, 0), ("WES", "SUM", 3, 1),
        ("NOR", "HAR", 1, 1), ("EAS", "WES", 2, 3), ("SUM", "RIV", 0, 2),
        ("RIV", "HAR", 1, 1), ("NOR", "WES", 2, 0), ("EAS", "SUM", 1, 0),
        ("WES", "RIV", 1, 2), ("HAR", "SUM", 3, 1), ("EAS", "NOR", 0, 2),
        ("RIV", "EAS", 4, 0), ("SUM", "NOR", 2, 2), ("HAR", "WES", 1, 2),
    ]

    # For the sample games, pick each goal's scorer at random.
    # Forwards get extra chances, so they score the most (like in real life).
    random.seed(7)   # same "random" picks every run
    first_match_day = date.today() - timedelta(weeks=5)

    def pick_scorers(team_code, goals):
        roster = league.teams[team_code].players
        weighted = roster + [roster[0], roster[0]]   # roster[0] is the forward
        return [random.choice(weighted).player_id for _ in range(goals)]

    for number, (home, away, home_goals, away_goals) in enumerate(results):
        match_day = first_match_day + timedelta(weeks=number // 3)   # 3 games a week
        league.record_match(home, away, home_goals, away_goals,
                            pick_scorers(home, home_goals),
                            pick_scorers(away, away_goals), match_day)


# ---------------------------------------------------------------------
# Helpers for safe user input
# ---------------------------------------------------------------------
def ask_code(prompt):
    """Reads an ID like 'riv' and cleans it up to 'RIV'."""
    return input(prompt).strip().upper()


def ask_int(prompt, minimum=0):
    """Keeps asking until the user types a whole number >= minimum."""
    while True:
        answer = input(prompt).strip()
        try:
            number = int(answer)
            if number < minimum:
                print(f"Please enter a number of at least {minimum}.")
            else:
                return number
        except ValueError:
            print("That's not a whole number, try again.")


def ask_scorers(team, goals):
    """Asks for the player ID of each goal's scorer."""
    scorer_ids = []
    if goals > 0:
        print(f"{team.name} players:")
        for player in team.players:
            print(player)
    for number in range(1, goals + 1):
        scorer_ids.append(ask_code(f"Who scored {team.name}'s goal #{number}? Player ID: "))
    return scorer_ids


# ---------------------------------------------------------------------
# Main menu
# ---------------------------------------------------------------------
MENU = """
===== League Menu =====
1. View standings
2. View teams and players
3. View match results
4. Record a match result
5. Add a team
6. Add a player
7. Show season report
8. Save standings and results to CSV
0. Quit
"""


def main():
    pd.set_option("display.width", 140)
    league = League("Metro Soccer League")
    load_sample_data(league)
    print(f"Welcome to the {league.name}! Sample season data has been loaded.")

    while True:
        print(MENU)
        choice = input("Choose an option: ").strip()

        try:
            if choice == "1":
                league.print_standings()

            elif choice == "2":
                for team in league.teams.values():
                    print(team)
                    for player in team.players:
                        print(player)

            elif choice == "3":
                for match in league.matches:
                    print(match)

            elif choice == "4":
                home_code = ask_code("Home team code: ")
                away_code = ask_code("Away team code: ")
                home, away = league.check_fixture(home_code, away_code)
                home_goals = ask_int(f"Goals scored by {home.name}: ")
                away_goals = ask_int(f"Goals scored by {away.name}: ")
                home_scorers = ask_scorers(home, home_goals)
                away_scorers = ask_scorers(away, away_goals)
                match = league.record_match(home.code, away.code, home_goals,
                                            away_goals, home_scorers, away_scorers)
                print("Result saved:", match)

            elif choice == "5":
                code = ask_code("New team code (3 letters, e.g. LAK): ")
                name = input("Team name: ").strip()
                league.add_team(code, name)
                print(f"Added {name}.")

            elif choice == "6":
                team_code = ask_code("Team code: ")
                league.find_team(team_code)       # check the team exists first
                player_id = ask_code("New player ID (e.g. RIV5): ")
                name = input("Player name: ").strip()
                position = input("Position (Forward/Midfielder/Defender/Goalkeeper): ").strip().title()
                league.add_player(player_id, name, position, team_code)
                print(f"Added {name}.")

            elif choice == "7":
                league.print_report()

            elif choice == "8":
                files = league.export_csv()
                print("Saved:", ", ".join(files))

            elif choice == "0":
                print("Goodbye!")
                break

            else:
                print("Please choose a number from the menu.")

        except LeagueError as error:
            # a rule was broken (e.g. unknown team): show the message, keep running
            print("Sorry:", error)


if __name__ == "__main__":
    main()
