"""
Tournament Bracket Application using CustomTkinter
Single-elimination tournament bracket visualization
"""

import customtkinter as ctk
from typing import Dict, List, Optional
import sys
import os


# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from database.mysql_manager import MySQLManager
    from config.settings import DATABASE_CONFIG
except ImportError:
    MySQLManager = None
    DATABASE_CONFIG = None

# Set appearance mode and color theme
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class MatchFrame(ctk.CTkFrame):
    """Individual match display frame"""

    def __init__(self, parent, match_data: Dict, **kwargs):
        """Display one matchup with scores and highlight the winning team when known."""
        super().__init__(parent, **kwargs)

        self.match_data = match_data
        self.setup_ui()

    def setup_ui(self):
        """Setup the match UI elements"""
        # Team A
        team_a = self.match_data.get('team_a', 'TBD')
        score_a = self.match_data.get('score_a', 0)

        # Team B
        team_b = self.match_data.get('team_b', 'TBD')
        score_b = self.match_data.get('score_b', 0)

        # Determine winner
        winner = self.match_data.get('winner')
        if not winner and score_a != score_b:
            winner = team_a if score_a > score_b else team_b

        # Team A label
        team_a_color = "green" if winner == team_a else "gray"
        team_a_font = ctk.CTkFont(weight="bold" if winner == team_a else "normal")

        self.team_a_label = ctk.CTkLabel(
            self,
            text=team_a,
            font=team_a_font,
            text_color=team_a_color
        )
        self.team_a_label.pack(pady=2)

        # Score label
        score_text = f"{score_a} - {score_b}" if score_a or score_b else "vs"
        self.score_label = ctk.CTkLabel(
            self,
            text=score_text,
            font=ctk.CTkFont(size=12)
        )
        self.score_label.pack(pady=1)

        # Team B label
        team_b_color = "green" if winner == team_b else "gray"
        team_b_font = ctk.CTkFont(weight="bold" if winner == team_b else "normal")

        self.team_b_label = ctk.CTkLabel(
            self,
            text=team_b,
            font=team_b_font,
            text_color=team_b_color
        )
        self.team_b_label.pack(pady=2)


class TournamentApp(ctk.CTk):
    """Main tournament bracket application"""

    def __init__(self, data_manager=None, tournament_data=None):
        super().__init__()

        self.title("Sports Tournament Bracket")
        self.geometry("1200x700")

        self.data_manager = data_manager

        raw_bracket = tournament_data.get('bracket', {}) if tournament_data else self.create_tournament_data()
        self.rounds = self.normalize_rounds(raw_bracket)

        self.setup_ui()

    def create_tournament_data(self) -> Dict:
        """Create tournament data from database or sample data"""
        if self.data_manager:
            return self.load_from_database()

        return {
            'round_1': [
                {'team_a': 'Lakers', 'team_b': 'Warriors', 'score_a': 108, 'score_b': 95},
                {'team_a': 'Celtics', 'team_b': 'Heat', 'score_a': 112, 'score_b': 98},
                {'team_a': 'Nuggets', 'team_b': 'Suns', 'score_a': 89, 'score_b': 102},
                {'team_a': 'Bucks', 'team_b': 'Nets', 'score_a': 118, 'score_b': 107},
                {'team_a': 'Clippers', 'team_b': 'Mavs', 'score_a': 95, 'score_b': 103},
                {'team_a': 'Sixers', 'team_b': 'Knicks', 'score_a': 124, 'score_b': 109},
                {'team_a': 'Grizzlies', 'team_b': 'Kings', 'score_a': 87, 'score_b': 91},
                {'team_a': 'Pelicans', 'team_b': 'Jazz', 'score_a': 115, 'score_b': 98}
            ],
            'quarterfinals': [
                {'team_a': 'Lakers', 'team_b': 'Celtics', 'score_a': 101, 'score_b': 108},
                {'team_a': 'Suns', 'team_b': 'Bucks', 'score_a': 95, 'score_b': 112},
                {'team_a': 'Mavs', 'team_b': 'Sixers', 'score_a': 118, 'score_b': 105},
                {'team_a': 'Kings', 'team_b': 'Pelicans', 'score_a': 92, 'score_b': 107}
            ],
            'semifinals': [
                {'team_a': 'Celtics', 'team_b': 'Bucks', 'score_a': 125, 'score_b': 112},
                {'team_a': 'Mavs', 'team_b': 'Pelicans', 'score_a': 109, 'score_b': 98}
            ],
            'final': [
                {'team_a': 'Celtics', 'team_b': 'Mavs', 'score_a': 118, 'score_b': 106}
            ]
        }

    def load_from_database(self) -> Dict:
        """Load tournament data from database games"""
        try:
            games = self.data_manager.get_all_games()
            basketball_games = [g for g in games if g.sport.lower() == 'basketball']

            if len(basketball_games) < 8:
                return self.create_sample_data()

            # Create tournament structure from recent games
            tournament = {'round_1': [], 'quarterfinals': [], 'semifinals': [], 'final': []}

            for i in range(0, min(8, len(basketball_games))):
                game = basketball_games[i]
                score_parts = game.score.split('-')
                if len(score_parts) == 2:
                    tournament['round_1'].append({
                        'team_a': game.team_a,
                        'team_b': game.team_b,
                        'score_a': int(score_parts[0].strip()),
                        'score_b': int(score_parts[1].strip())
                    })

            # Generate subsequent rounds from winners
            self.generate_tournament_rounds(tournament)
            return tournament

        except Exception:
            return self.create_sample_data()

    def create_sample_data(self):
        """Fallback sample data"""
        return {
            'round_1': [
                {'team_a': 'Lakers', 'team_b': 'Warriors', 'score_a': 108, 'score_b': 95},
                {'team_a': 'Celtics', 'team_b': 'Heat', 'score_a': 112, 'score_b': 98}
            ],
            'quarterfinals': [{'team_a': 'Lakers', 'team_b': 'Celtics', 'score_a': 101, 'score_b': 108}],
            'semifinals': [{'team_a': 'Celtics', 'team_b': 'TBD', 'score_a': 0, 'score_b': 0}],
            'final': [{'team_a': 'Celtics', 'team_b': 'TBD', 'score_a': 118, 'score_b': 0}]
        }

    def generate_tournament_rounds(self, tournament):
        """Generate subsequent tournament rounds"""
        import random

        # Get winners from round 1
        winners = []
        for match in tournament['round_1']:
            winner = match['team_a'] if match['score_a'] > match['score_b'] else match['team_b']
            winners.append(winner)

        # Generate quarterfinals
        for i in range(0, len(winners), 2):
            if i + 1 < len(winners):
                score_a, score_b = random.randint(85, 120), random.randint(85, 120)
                tournament['quarterfinals'].append({
                    'team_a': winners[i],
                    'team_b': winners[i + 1],
                    'score_a': score_a,
                    'score_b': score_b
                })

    def setup_ui(self):
        """Setup the main UI layout"""
        # Main container
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Title
        title_label = ctk.CTkLabel(
            main_frame,
            text="🏆 TOURNAMENT BRACKET",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.pack(pady=10)

        # Bracket container
        bracket_frame = ctk.CTkFrame(main_frame)
        bracket_frame.pack(fill="both", expand=True, padx=10, pady=10)

        for i in range(len(self.rounds) + 1):
            bracket_frame.grid_columnconfigure(i, weight=1)

        self.create_bracket_layout(bracket_frame)

    def create_bracket_layout(self, parent):
        """Create the tournament bracket layout dynamically from rounds."""
        for col, round_info in enumerate(self.rounds):
            label = ctk.CTkLabel(parent, text=round_info['label'], font=ctk.CTkFont(weight="bold"))
            label.grid(row=0, column=col, pady=5)

            for i, match in enumerate(round_info['matches']):
                match_frame = MatchFrame(parent, match, width=150, height=80)
                match_frame.grid(row=i+1, column=col, padx=5, pady=8, sticky="ew")

        # Champion column
        champ_col = len(self.rounds)
        parent.grid_columnconfigure(champ_col, weight=1)
        champ_label = ctk.CTkLabel(parent, text="CHAMPION", font=ctk.CTkFont(weight="bold"))
        champ_label.grid(row=0, column=champ_col, pady=5)

        champion = self._compute_champion()
        champ_frame = ctk.CTkFrame(parent, width=150, height=100, fg_color="gold")
        champ_frame.grid(row=2, column=champ_col, padx=5, pady=20, sticky="ew")

        trophy_label = ctk.CTkLabel(
            champ_frame,
            text="🏆",
            font=ctk.CTkFont(size=30)
        )
        trophy_label.pack(pady=5)

        champ_name = champion or "TBD"
        champion_name = ctk.CTkLabel(
            champ_frame,
            text=champ_name,
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="black"
        )
        champion_name.pack()

    def normalize_rounds(self, bracket: Dict) -> List[Dict]:
        """Convert various bracket shapes (round_1/round_2 or quarterfinals/etc.) into ordered rounds."""
        if not bracket or not isinstance(bracket, dict):
            return [{'label': 'Round 1', 'matches': []}]

        # Prefer round_n style if present
        round_keys = [k for k in bracket.keys() if k.startswith('round_')]
        rounds: List[Dict] = []

        if round_keys:
            round_keys = sorted(round_keys, key=lambda x: int(x.split('_')[1]))
            labels_map = {1: 'Quarterfinals', 2: 'Semifinals', 3: 'Final', 4: 'Champion'}
            for key in round_keys:
                num = int(key.split('_')[1])
                label = labels_map.get(num, f"Round {num}")
                rounds.append({'label': label, 'matches': bracket.get(key, []) or []})
        else:
            # Legacy keys
            legacy_order = [
                ('round_1', 'Round 1'),
                ('quarterfinals', 'Quarterfinals'),
                ('semifinals', 'Semifinals'),
                ('final', 'Final')
            ]
            for key, label in legacy_order:
                if key in bracket:
                    rounds.append({'label': label, 'matches': bracket.get(key, []) or []})

        if not rounds:
            rounds.append({'label': 'Round 1', 'matches': []})
        return rounds

    def _compute_champion(self) -> Optional[str]:
        """Return the final winner if the last match has a decisive score, else None."""
        # Use last round winner if available
        if not self.rounds:
            return None
        last_round = self.rounds[-1]['matches']
        if not last_round:
            return None
        final_match = last_round[0]
        a, b = final_match.get('team_a'), final_match.get('team_b')
        sa, sb = final_match.get('score_a', 0), final_match.get('score_b', 0)
        if sa > sb:
            return a
        if sb > sa:
            return b
        return None


def main():
    """Run the tournament bracket application"""
    data_manager = None

    if MySQLManager and DATABASE_CONFIG:
        try:
            data_manager = MySQLManager(**DATABASE_CONFIG)
            data_manager.connect()
        except Exception:
            pass

    app = TournamentApp(data_manager)
    app.mainloop()


if __name__ == "__main__":
    main()
