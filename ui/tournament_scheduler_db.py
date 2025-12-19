"""
Tournament Scheduler - Schedule tournament events and visualize brackets
Uses database storage
"""

import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from datetime import datetime, timedelta
import subprocess
import sys
import os



class TournamentScheduler(tk.Frame):
    """Tournament scheduler with bracket visualization"""

    def __init__(self, parent, data_manager, current_user):
        super().__init__(parent, bg="#0a0e27")
        self.data_manager = data_manager
        self.current_user = current_user
        self.scheduled_tournaments = []

        self.setup_ui()
        self.load_scheduled_tournaments()

    def setup_ui(self):
        """Setup the tournament scheduler UI - List-first approach"""
        # Header with action button
        header_frame = tk.Frame(self, bg="#0a0e27")
        header_frame.pack(fill=tk.X, pady=(0, 10), padx=20)

        title_label = tk.Label(
            header_frame,
            text="🏆 Tournament Manager",
            bg="#0a0e27",
            fg="#6366f1",
            font=("Segoe UI", 24, "bold")
        )
        title_label.pack(side=tk.LEFT, expand=True)

        new_tournament_btn = tk.Button(
            header_frame,
            text="➕ New Tournament",
            command=self.show_tournament_form,
            bg="#10b981",
            fg="white",
            font=("Segoe UI", 11, "bold"),
            bd=0,
            padx=20,
            pady=10,
            cursor="hand2"
        )
        new_tournament_btn.pack(side=tk.RIGHT)

        # Main tournament list (takes most of the space)
        list_frame = tk.Frame(self, bg="#0a0e27")
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        self.setup_tournament_list(list_frame)

    def show_tournament_form(self):
        """Show tournament creation form in a modal window"""
        form_window = tk.Toplevel(self)
        form_window.title("Create New Tournament")
        form_window.geometry("500x700")
        form_window.configure(bg="#0a0e27")
        form_window.resizable(False, False)

        # Center on screen
        form_window.transient(self)
        form_window.grab_set()

        # Scrollable form
        canvas = tk.Canvas(form_window, bg="#0a0e27", highlightthickness=0)
        scrollbar = ttk.Scrollbar(form_window, orient=tk.VERTICAL, command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="#0a0e27")

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Form fields
        tk.Label(scrollable_frame, text="Tournament Setup", bg="#0a0e27", fg="#6366f1",
                font=("Segoe UI", 14, "bold")).pack(pady=(15, 20), padx=20)

        # Tournament Name
        tk.Label(scrollable_frame, text="Tournament Name *", bg="#0a0e27", fg="#f8fafc",
                font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=20, pady=(10, 3))
        name_entry = tk.Entry(scrollable_frame, font=("Segoe UI", 10), width=40,
                             bg="#252b48", fg="#f8fafc", insertbackground="white")
        name_entry.pack(padx=20, pady=(0, 10))

        # Sport Selection
        tk.Label(scrollable_frame, text="Sport *", bg="#0a0e27", fg="#f8fafc",
                font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=20, pady=(10, 3))
        sport_var = tk.StringVar()
        sport_combo = ttk.Combobox(scrollable_frame, textvariable=sport_var, state="readonly", width=37)
        sport_combo.pack(padx=20, pady=(0, 10))

        # Populate sports
        try:
            sports = self.data_manager.fetch_sports()
            sport_options = {s['name']: s['id'] for s in sports}
        except:
            sport_options = {"Basketball": 2, "Soccer": 1, "Football": 3}
        sport_combo['values'] = list(sport_options.keys())
        if sport_options:
            sport_var.set(next(iter(sport_options.keys())))

        # League Selection
        tk.Label(scrollable_frame, text="League *", bg="#0a0e27", fg="#f8fafc",
                font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=20, pady=(10, 3))
        league_var = tk.StringVar()
        league_combo = ttk.Combobox(scrollable_frame, textvariable=league_var, state="readonly", width=37)
        league_combo.pack(padx=20, pady=(0, 10))

        def update_leagues(*args):
            try:
                sport_id = sport_options.get(sport_var.get())
                if sport_id:
                    leagues = self.data_manager.fetch_leagues(sport_id=sport_id)
                    league_options = {l['name']: l['id'] for l in leagues}
                    league_combo['values'] = list(league_options.keys())
                    if league_options:
                        league_var.set(next(iter(league_options.keys())))
            except:
                pass

        sport_var.trace("w", update_leagues)
        update_leagues()

        # Date
        tk.Label(scrollable_frame, text="Tournament Date *", bg="#0a0e27", fg="#f8fafc",
                font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=20, pady=(10, 3))
        date_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        date_entry = DateEntry(scrollable_frame, textvariable=date_var, background='#6366f1',
                              foreground='white', borderwidth=2, font=("Segoe UI", 10),
                              date_pattern='yyyy-mm-dd')
        date_entry.pack(padx=20, pady=(0, 10))

        # Time
        tk.Label(scrollable_frame, text="Start Time (HH:MM) *", bg="#0a0e27", fg="#f8fafc",
                font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=20, pady=(10, 3))
        time_var = tk.StringVar(value="15:00")
        time_entry = tk.Entry(scrollable_frame, textvariable=time_var, font=("Segoe UI", 10), width=40,
                             bg="#252b48", fg="#f8fafc", insertbackground="white")
        time_entry.pack(padx=20, pady=(0, 10))

        # Tournament Size
        tk.Label(scrollable_frame, text="Tournament Size *", bg="#0a0e27", fg="#f8fafc",
                font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=20, pady=(10, 3))
        size_var = tk.StringVar(value="8")
        size_combo = ttk.Combobox(scrollable_frame, textvariable=size_var,
                                 values=["4", "8", "16", "32", "64", "128"], state="readonly", width=37)
        size_combo.pack(padx=20, pady=(0, 15))

        # Team Selection (Searchable with Listbox)
        tk.Label(scrollable_frame, text="Select Teams (Click to select/deselect)", bg="#0a0e27", fg="#f8fafc",
                font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=20, pady=(10, 3))

        search_var = tk.StringVar()
        search_entry = tk.Entry(scrollable_frame, textvariable=search_var, font=("Segoe UI", 10),
                               width=40, bg="#252b48", fg="#f8fafc", insertbackground="white")
        search_entry.pack(padx=20, pady=(0, 5))
        search_entry.insert(0, "Search teams...")

        team_frame = tk.Frame(scrollable_frame, bg="#252b48", height=150)
        team_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 10))

        # Use Listbox instead of Treeview for better selection
        team_listbox = tk.Listbox(team_frame, bg="#1e2238", fg="#f8fafc", selectmode=tk.MULTIPLE,
                                 font=("Segoe UI", 10), height=8, activestyle="none",
                                 highlightthickness=0, borderwidth=1, relief=tk.FLAT)
        team_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        team_scrollbar = ttk.Scrollbar(team_frame, orient=tk.VERTICAL, command=team_listbox.yview)
        team_listbox.configure(yscrollcommand=team_scrollbar.set)
        team_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Load teams into form
        all_teams = set()
        try:
            # Try to get teams from database
            teams_list = self.data_manager.fetch_teams()
            for team in teams_list:
                if team.get('name'):
                    all_teams.add(team['name'])
        except:
            pass

        default_teams = [
            "Lakers", "Warriors", "Celtics", "Heat", "Nuggets", "Suns", "Bucks", "Nets",
            "Real Madrid", "Barcelona", "Manchester United", "Liverpool", "Chelsea", "Arsenal",
            "Bayern Munich", "PSG", "Juventus", "AC Milan"
        ]
        all_teams.update(default_teams)

        def load_teams_filter(*args):
            team_listbox.delete(0, tk.END)
            search_text = search_var.get().lower()
            for team in sorted(all_teams):
                if search_text in team.lower():
                    team_listbox.insert(tk.END, team)

        search_var.trace("w", load_teams_filter)
        load_teams_filter()

        # Selected count label
        count_label = tk.Label(scrollable_frame, text="Selected: 0/8", bg="#0a0e27", fg="#94a3b8",
                              font=("Segoe UI", 9))
        count_label.pack(anchor="w", padx=20, pady=(0, 10))

        def update_count(*args):
            required = int(size_var.get())
            selected = len(team_listbox.curselection())
            count_label.config(text=f"Selected: {selected}/{required}")

        team_listbox.bind("<<ListboxSelect>>", update_count)
        size_var.trace("w", lambda *args: count_label.config(text=f"Selected: {len(team_listbox.curselection())}/{size_var.get()}"))

        # Status message
        status_label = tk.Label(scrollable_frame, text="", bg="#0a0e27", fg="#94a3b8",
                               font=("Segoe UI", 9))
        status_label.pack(pady=(0, 10), padx=20)

        # Create button
        def create_tournament():
            # Validation
            name = name_entry.get().strip()
            sport = sport_var.get()
            league = league_var.get()
            date_str = date_var.get()
            time_str = time_var.get()
            size = int(size_var.get())
            teams = [team_listbox.get(i) for i in team_listbox.curselection()]

            if not name:
                status_label.config(text="❌ Tournament name required", fg="#ef4444")
                return
            if not sport or sport.startswith("--"):
                status_label.config(text="❌ Sport required", fg="#ef4444")
                return
            if not league or league.startswith("--"):
                status_label.config(text="❌ League required", fg="#ef4444")
                return
            if len(teams) != size:
                status_label.config(text=f"❌ Select exactly {size} teams", fg="#ef4444")
                return

            # Prevent duplicate team selections
            if len(set(t.lower().strip() for t in teams)) != len(teams):
                status_label.config(text="❌ Each team can appear only once", fg="#ef4444")
                return

            # Parse date/time
            try:
                event_date = datetime.strptime(date_str, "%Y-%m-%d").date()
                event_time = datetime.strptime(time_str, "%H:%M").time()
            except ValueError:
                status_label.config(text="❌ Invalid date/time format", fg="#ef4444")
                return

            # Real-world guardrails: no past events and avoid extreme future planning (> 2 years)
            today = datetime.now().date()
            if event_date < today or (event_date == today and event_time <= datetime.now().time()):
                status_label.config(text="❌ Cannot schedule tournaments in the past", fg="#ef4444")
                return
            if (event_date - today).days > 730:
                status_label.config(text="⚠️ Date is more than 2 years out; pick a nearer date", fg="#f59e0b")
                return

            # Create tournament
            try:
                sport_id = sport_options.get(sport)
                # Get league_id from the league_options dict
                league_options = {}
                if sport_id:
                    leagues = self.data_manager.fetch_leagues(sport_id=sport_id)
                    league_options = {l['name']: l['id'] for l in leagues}
                league_id = league_options.get(league)
                if not league_id:
                    status_label.config(text="❌ League not found for this sport", fg="#ef4444")
                    return

                # Conflict checks against existing events for selected teams
                try:
                    team_records = self.data_manager.fetch_teams(sport_id=sport_id) or []
                    team_name_to_id = {t['name'].lower(): t['id'] for t in team_records if t.get('name') and t.get('id')}
                    selected_team_ids = [team_name_to_id.get(t.lower()) for t in teams]

                    # Only check conflicts for teams that already exist in DB
                    existing_events = self.data_manager.fetch_events()
                    for ev in existing_events:
                        ev_date = ev.get('event_date')
                        ev_date_str = str(ev_date)
                        ev_time_str = str(ev.get('start_time'))

                        same_day = ev_date_str == str(event_date)
                        if not same_day:
                            continue

                        ev_home = ev.get('home_team_id')
                        ev_away = ev.get('away_team_id')

                        # Team playing elsewhere the same day/time
                        for tid in selected_team_ids:
                            if not tid:
                                continue
                            if tid in (ev_home, ev_away):
                                # If exact same time
                                if ev_time_str == event_time.strftime("%H:%M"):
                                    status_label.config(
                                        text=f"⚠️ Team conflict: a selected team already plays at {ev_time_str}",
                                        fg="#f59e0b")
                                    return
                                # Cap per-day appearances to reduce fatigue
                                # Count handled below; here just note clash

                    # Daily load warning (max 2 games per day per team)
                    if selected_team_ids:
                        for tid, name in zip(selected_team_ids, teams):
                            if not tid:
                                continue
                            games_today = sum(1 for ev in existing_events
                                              if str(ev.get('event_date')) == str(event_date)
                                              and tid in (ev.get('home_team_id'), ev.get('away_team_id')))
                            if games_today >= 2:
                                status_label.config(
                                    text=f"⚠️ {name} already has {games_today} games that day", fg="#f59e0b")
                                return
                except Exception:
                    # If anything fails, skip conflict checks to avoid blocking creation
                    pass

                tournament_event = {
                    "name": name,
                    "sport": sport,
                    "teams": teams,
                    "status": "scheduled",
                    "created": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "bracket": self.generate_empty_bracket(teams),
                    "date": str(event_date),
                    "time": event_time.strftime("%H:%M"),
                    "saved_to_db": False
                }

                self.scheduled_tournaments.append(tournament_event)
                self.save_scheduled_tournaments()
                self.refresh_tournament_list()

                created = self.create_round_events(tournament_event, league_id, sport_id, event_date, event_time)
                if created:
                    status_label.config(text=f"✅ Tournament '{name}' created!", fg="#10b981")
                    form_window.after(1500, form_window.destroy)
                else:
                    status_label.config(text="⚠️ Tournament saved but events pending", fg="#f59e0b")
                    form_window.after(2000, form_window.destroy)
            except Exception as e:
                status_label.config(text=f"❌ Error: {str(e)}", fg="#ef4444")

        create_btn = tk.Button(scrollable_frame, text="✅ Create Tournament", command=create_tournament,
                              bg="#10b981", fg="white", font=("Segoe UI", 11, "bold"), bd=0, padx=20, pady=10)
        create_btn.pack(pady=(20, 15), padx=20, fill=tk.X)

    def setup_form(self, parent):
        """Legacy form setup - now unused but kept for compatibility"""
        pass

    def setup_tournament_list(self, parent):
        """Setup scheduled tournaments list with action buttons below"""
        list_title = tk.Label(
            parent,
            text="🏆 Active Tournaments",
            bg="#0a0e27",
            fg="#f8fafc",
            font=("Segoe UI", 14, "bold")
        )
        list_title.pack(pady=(0, 10))

        # Tournament tree view
        tree_frame = tk.Frame(parent, bg="#0a0e27")
        tree_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        columns = ("Name", "Sport", "Date", "Time", "Status", "Winner")
        self.tournament_tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=15)

        # Configure columns
        for col in columns:
            self.tournament_tree.heading(col, text=col)

        self.tournament_tree.column("Name", width=180)
        self.tournament_tree.column("Sport", width=80)
        self.tournament_tree.column("Date", width=90)
        self.tournament_tree.column("Time", width=70)
        self.tournament_tree.column("Status", width=100)
        self.tournament_tree.column("Winner", width=120)

        self.tournament_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        tree_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.tournament_tree.yview)
        self.tournament_tree.configure(yscrollcommand=tree_scrollbar.set)
        tree_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Action buttons - organized in groups
        action_frame = tk.Frame(parent, bg="#0a0e27")
        action_frame.pack(fill=tk.X, pady=10)

        # Row 1: View & Status actions
        row1 = tk.Frame(action_frame, bg="#0a0e27")
        row1.pack(fill=tk.X, pady=(0, 5))

        view_bracket_btn = tk.Button(
            row1, text="🏆 View Bracket", command=self.view_bracket,
            bg="#6366f1", fg="white", font=("Segoe UI", 9, "bold"),
            bd=0, padx=12, pady=6, cursor="hand2"
        )
        view_bracket_btn.pack(side=tk.LEFT, padx=3)

        score_btn = tk.Button(
            row1, text="✏️ Edit Scores", command=self.edit_scores,
            bg="#8b5cf6", fg="white", font=("Segoe UI", 9, "bold"),
            bd=0, padx=12, pady=6, cursor="hand2"
        )
        score_btn.pack(side=tk.LEFT, padx=3)

        progress_btn = tk.Button(
            row1, text="▶️ In Progress", command=self.mark_in_progress,
            bg="#0ea5e9", fg="white", font=("Segoe UI", 9, "bold"),
            bd=0, padx=12, pady=6, cursor="hand2"
        )
        progress_btn.pack(side=tk.LEFT, padx=3)

        complete_btn = tk.Button(
            row1, text="✅ Complete", command=self.complete_tournament,
            bg="#22c55e", fg="white", font=("Segoe UI", 9, "bold"),
            bd=0, padx=12, pady=6, cursor="hand2"
        )
        complete_btn.pack(side=tk.LEFT, padx=3)

        # Row 2: Bracket management actions
        row2 = tk.Frame(action_frame, bg="#0a0e27")
        row2.pack(fill=tk.X, pady=(0, 5))

        advance_btn = tk.Button(
            row2, text="➡️ Advance", command=self.advance_bracket,
            bg="#0d9488", fg="white", font=("Segoe UI", 9, "bold"),
            bd=0, padx=12, pady=6, cursor="hand2"
        )
        advance_btn.pack(side=tk.LEFT, padx=3)

        winners_btn = tk.Button(
            row2, text="👑 Winners", command=self.show_round_winners,
            bg="#f59e0b", fg="white", font=("Segoe UI", 9, "bold"),
            bd=0, padx=12, pady=6, cursor="hand2"
        )
        winners_btn.pack(side=tk.LEFT, padx=3)

        delete_btn = tk.Button(
            row2, text="🗑️ Delete", command=self.delete_tournament,
            bg="#dc2626", fg="white", font=("Segoe UI", 9, "bold"),
            bd=0, padx=12, pady=6, cursor="hand2"
        )
        delete_btn.pack(side=tk.LEFT, padx=3)

    def load_teams(self):
        """Legacy method - teams now loaded in modal form"""
        pass

    def load_sports(self):
        """Load sports list from DB; fallback to defaults."""
        try:
            sports = self.data_manager.fetch_sports()
            return {s['name']: s['id'] for s in sports}
        except Exception:
            return {"Basketball": 2, "Soccer": 1, "Football": 3}

    def show_status(self, message, status_type="info"):
        """Show status message using messagebox"""
        if status_type == "error":
            messagebox.showerror("Error", message)
        elif status_type == "warning":
            messagebox.showwarning("Warning", message)
        elif status_type == "success":
            messagebox.showinfo("Success", message)
        else:
            messagebox.showinfo("Info", message)

    def load_leagues_for_sport(self, sport_id: int):
        """Load leagues for a given sport."""
        try:
            if sport_id:
                leagues = self.data_manager.fetch_leagues(sport_id=sport_id)
                return {l['name']: l['id'] for l in leagues}
        except Exception:
            pass
        return {}

    def load_sports_options(self):
        """Alias for load_sports for compatibility"""
        return self.load_sports()

    def load_leagues_options(self, sport_id: int):
        """Alias for load_leagues_for_sport for compatibility"""
        return self.load_leagues_for_sport(sport_id)

    def schedule_tournament(self):
        """Legacy method - now handled in show_tournament_form modal"""
        pass

    def mark_in_progress(self):
        """Set the selected tournament to 'in progress' and persist the change."""
        selection = self.tournament_tree.selection()
        if not selection:
            self.show_status("❌ Please select a tournament", "error")
            return
        item = self.tournament_tree.item(selection[0])
        name = item['values'][0]
        tournament = next((t for t in self.scheduled_tournaments if t['name'] == name), None)
        if not tournament:
            self.show_status("❌ Tournament not found", "error")
            return
        tournament['status'] = 'in_progress'
        self._persist_status(tournament)
        self.refresh_tournament_list()
        self.show_status(f"▶️ '{name}' marked In Progress", "info")

    def complete_tournament(self):
        """Finish a tournament, pick a winner from scores, and save the result."""
        selection = self.tournament_tree.selection()
        if not selection:
            self.show_status("❌ Please select a tournament", "error")
            return
        item = self.tournament_tree.item(selection[0])
        name = item['values'][0]
        tournament = next((t for t in self.scheduled_tournaments if t['name'] == name), None)
        if not tournament:
            self.show_status("❌ Tournament not found", "error")
            return

        # Pick winner from bracket or teams
        winner = self.pick_winner(tournament)
        tournament['winner'] = winner
        tournament['status'] = 'completed'
        # store winner in bracket data for persistence
        bracket = tournament.get('bracket', {}) or {}
        bracket['winner'] = winner
        tournament['bracket'] = bracket

        self._persist_status(tournament)
        self.refresh_tournament_list()
        self.show_status(f"✅ '{name}' completed! Winner: {winner}", "success")

    def edit_scores(self):
        """Open a modal that lets students enter or adjust scores for every round."""
        selection = self.tournament_tree.selection()
        if not selection:
            self.show_status("❌ Please select a tournament", "error")
            return

        item = self.tournament_tree.item(selection[0])
        name = item['values'][0]
        tournament = next((t for t in self.scheduled_tournaments if t['name'] == name), None)
        if not tournament:
            self.show_status("❌ Tournament not found", "error")
            return

        bracket = tournament.get('bracket') or {}
        round_keys = sorted([k for k in bracket.keys() if k.startswith('round_')], key=lambda x: int(x.split('_')[1]))
        if not round_keys:
            self.show_status("⚠️ No matches to edit", "warning")
            return

        dialog = tk.Toplevel(self)
        dialog.title(f"Edit Scores - {name}")
        dialog.configure(bg="#1e2238")

        entries = []
        for rkey in round_keys:
            matches = bracket.get(rkey, []) or []
            if not matches:
                continue

            round_num = int(rkey.split('_')[1])
            round_label = {1: "Quarterfinals", 2: "Semifinals", 3: "Final"}.get(round_num, f"Round {round_num}")

            tk.Label(dialog, text=round_label, bg="#1e2238", fg="#f8fafc", font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=12, pady=(10, 2))

            for idx, match in enumerate(matches):
                row = tk.Frame(dialog, bg="#1e2238")
                row.pack(fill=tk.X, padx=12, pady=4)

                tk.Label(row, text=f"Match {idx + 1}: {match.get('team_a')} vs {match.get('team_b')}", bg="#1e2238", fg="#f8fafc", font=("Segoe UI", 10, "bold")).pack(anchor="w")

                input_row = tk.Frame(row, bg="#1e2238")
                input_row.pack(fill=tk.X, pady=(4, 0))

                tk.Label(input_row, text="Score A", bg="#1e2238", fg="#cbd5e1", width=10, anchor="w").pack(side=tk.LEFT)
                score_a_var = tk.StringVar(value=str(match.get('score_a', 0)))
                tk.Entry(input_row, textvariable=score_a_var, width=6).pack(side=tk.LEFT, padx=(0, 10))

                tk.Label(input_row, text="Score B", bg="#1e2238", fg="#cbd5e1", width=10, anchor="w").pack(side=tk.LEFT)
                score_b_var = tk.StringVar(value=str(match.get('score_b', 0)))
                tk.Entry(input_row, textvariable=score_b_var, width=6).pack(side=tk.LEFT)

                entries.append((match, score_a_var, score_b_var))

        def save_scores():
            # Update all matches with current score values from entries
            for match, score_a_var, score_b_var in entries:
                try:
                    match['score_a'] = int(score_a_var.get())
                except ValueError:
                    match['score_a'] = 0
                try:
                    match['score_b'] = int(score_b_var.get())
                except ValueError:
                    match['score_b'] = 0

            # Ensure bracket is set on tournament
            tournament['bracket'] = bracket

            # Ensure tournament is saved to DB if not already
            if not tournament.get('saved_to_db'):
                self.save_scheduled_tournaments()

            # Auto-advance through all possible rounds
            max_iterations = 10  # safety limit
            iteration = 0
            while iteration < max_iterations:
                # Try to advance to next round
                progressed = self.build_next_rounds(tournament)
                if not progressed:
                    break  # No more rounds can be created
                iteration += 1

            # Set winner
            tournament['winner'] = self.pick_winner(tournament)
            fresh_bracket = tournament.get('bracket', {})  # Get fresh bracket reference
            fresh_bracket['winner'] = tournament['winner']

            # Always persist the updated bracket and status
            self._persist_status(tournament)

            # Refresh the list display (but keep local tournament data intact)
            self.refresh_tournament_list()

            # Show result message
            if tournament.get('winner'):
                self.show_status(f"💾 Scores saved! Champion: {tournament['winner']} 🏆 | Close and reopen bracket to see final", "success")
                dialog.after(500, lambda: self.show_champion_dialog(name, tournament['winner']))
            else:
                self.show_status(f"💾 Scores updated! Semifinals created. Close & reopen bracket to see changes.", "success")

            dialog.destroy()

        btn_row = tk.Frame(dialog, bg="#1e2238")
        btn_row.pack(fill=tk.X, padx=12, pady=12)
        tk.Button(btn_row, text="Save", command=save_scores, bg="#10b981", fg="white", font=("Segoe UI", 10, "bold"), bd=0, padx=12, pady=6, cursor="hand2").pack(side=tk.LEFT)
        tk.Button(btn_row, text="Cancel", command=dialog.destroy, bg="#475569", fg="white", font=("Segoe UI", 10, "bold"), bd=0, padx=12, pady=6, cursor="hand2").pack(side=tk.LEFT, padx=8)

    def pick_winner(self, tournament):
        """Return the champion by checking the deepest round that has a clear winner."""
        # Determine winner using the deepest completed round
        bracket = tournament.get('bracket', {}) or {}

        def round_winner(round_matches):
            for match in round_matches:
                if match.get('score_a', 0) > match.get('score_b', 0):
                    return match.get('team_a')
                if match.get('score_b', 0) > match.get('score_a', 0):
                    return match.get('team_b')
            return None

        # Check highest numbered round first
        round_keys = sorted([k for k in bracket.keys() if k.startswith('round_')], key=lambda x: int(x.split('_')[1]), reverse=True)
        for key in round_keys:
            winner = round_winner(bracket.get(key, []))
            if winner:
                return winner

        teams = tournament.get('teams', [])
        return teams[0] if teams else "Unknown"

    def compute_round_winners(self, tournament):
        """Return a mapping of round name -> winner name (if decided)."""
        bracket = tournament.get('bracket', {}) or {}
        winners = {}

        def round_winner(round_matches):
            for match in round_matches:
                if match.get('score_a', 0) > match.get('score_b', 0):
                    return match.get('team_a')
                if match.get('score_b', 0) > match.get('score_a', 0):
                    return match.get('team_b')
            return None

        round_keys = sorted([k for k in bracket.keys() if k.startswith('round_')], key=lambda x: int(x.split('_')[1]))
        for key in round_keys:
            w = round_winner(bracket.get(key, []))
            if w:
                winners[key] = w

        if bracket.get('winner'):
            winners['champion'] = bracket['winner']

        return winners

    def _persist_status(self, tournament):
        """Write the tournament status and bracket back to the database if an ID exists."""
        try:
            if tournament.get('id'):
                bracket_to_save = tournament.get('bracket', {})
                result = self.data_manager.update_tournament_status(
                    tournament['id'],
                    tournament['status'],
                    bracket_to_save
                )
            else:
                pass
        except Exception as e:
            print(f"❌ Error persisting tournament status: {e}", flush=True)

    def generate_empty_bracket(self, teams):
        """Generate empty tournament bracket"""
        import random
        shuffled_teams = teams.copy()
        random.shuffle(shuffled_teams)

        bracket = {"round_1": []}
        for i in range(0, len(teams), 2):
            bracket["round_1"].append({
                'team_a': shuffled_teams[i],
                'team_b': shuffled_teams[i + 1],
                'score_a': 0,
                'score_b': 0
            })

        return bracket

    def _get_or_create_team_id(self, team_name: str, sport_id: int, created_by: int):
        """Find team id by name (case-insensitive) or create it."""
        try:
            teams = self.data_manager.fetch_teams(sport_id=sport_id)
            for team in teams:
                if team['name'].lower() == team_name.lower():
                    return team['id']
            # create team if not found
            self.data_manager.add_team({
                'name': team_name,
                'sport_id': sport_id,
                'city': None,
                'created_by': created_by or 1
            })
            # refetch
            teams = self.data_manager.fetch_teams(sport_id=sport_id)
            for team in teams:
                if team['name'].lower() == team_name.lower():
                    return team['id']
        except Exception:
            return None
        return None

    def create_round_events(self, tournament_event, league_id, sport_id, event_date, event_time):
        """Create round-1 events in the main event scheduler."""
        created_by = self.current_user.get('id', 1) if self.current_user else 1
        bracket = tournament_event.get('bracket', {})
        round1 = bracket.get('round_1', [])
        success = True

        for match in round1:
            home_name = match.get('team_a')
            away_name = match.get('team_b')
            home_id = self._get_or_create_team_id(home_name, sport_id, created_by)
            away_id = self._get_or_create_team_id(away_name, sport_id, created_by)

            if not home_id or not away_id:
                success = False
                continue

            event_obj = {
                'league_id': league_id,
                'sport_id': sport_id,
                'home_team_id': home_id,
                'away_team_id': away_id,
                'event_date': event_date,
                'start_time': event_time,
                'venue': tournament_event['name'],
                'status': 'scheduled',
                'notes': f"Tournament: {tournament_event['name']}",
                'created_by': created_by
            }
            try:
                if not self.data_manager.add_event(event_obj):
                    success = False
            except Exception:
                success = False

        return success

    def refresh_tournament_list(self):
        """Refresh the table so students see the latest statuses and round winners."""
        for item in self.tournament_tree.get_children():
            self.tournament_tree.delete(item)

        for tournament in self.scheduled_tournaments:
            round_winners = self.compute_round_winners(tournament)
            stage_winner = round_winners.get('champion') or round_winners.get('round_2') or round_winners.get('round_3') or round_winners.get('round_1')
            self.tournament_tree.insert("", "end", values=(
                tournament['name'],
                tournament['sport'],
                tournament.get('date', 'N/A'),
                tournament.get('time', 'N/A'),
                tournament['status'],
                stage_winner or tournament.get('winner', 'TBD')
            ))

    def save_scheduled_tournaments(self):
        """Save tournaments to database"""
        try:
            for tournament in self.scheduled_tournaments:
                if not tournament.get('saved_to_db'):
                    tournament_data = {
                        'name': tournament['name'],
                        'sport': tournament['sport'],
                        'date': tournament.get('date'),
                        'time': tournament.get('time'),
                        'teams': tournament['teams'],
                        'bracket': tournament.get('bracket', {}),
                        'status': tournament.get('status', 'scheduled'),
                        'created_by': self.current_user.get('id', 1) if self.current_user else 1
                    }

                    new_id = self.data_manager.add_tournament(tournament_data)
                    if new_id:
                        tournament['id'] = new_id if isinstance(new_id, int) else tournament.get('id')
                        tournament['saved_to_db'] = True
            return True
        except Exception as e:
            self.show_status(f"❌ Error saving: {str(e)}", "error")
            return False

    def load_scheduled_tournaments(self):
        """Load tournaments from database"""
        try:
            tournaments = self.data_manager.get_all_tournaments()
            self.scheduled_tournaments = []

            for tournament in tournaments:
                raw_teams = tournament.get('teams', []) or []
                teams = raw_teams
                if isinstance(raw_teams, str):
                    teams = [t.strip() for t in raw_teams.split(',') if t.strip()]

                bracket_raw = tournament.get('bracket_data', {})
                # Deserialize bracket data
                if isinstance(bracket_raw, str):
                    bracket = self.data_manager._deserialize_bracket(bracket_raw)
                elif isinstance(bracket_raw, dict):
                    bracket = bracket_raw
                else:
                    bracket = {}
                winner = None
                if isinstance(bracket_raw, dict):
                    winner = bracket_raw.get('winner')
                elif isinstance(bracket_raw, str):
                    winner = bracket_raw.strip() or None

                tournament_data = {
                    'id': tournament['id'],
                    'name': tournament['name'],
                    'sport': tournament['sport'],
                    'date': str(tournament['tournament_date']) if tournament['tournament_date'] else 'N/A',
                    'time': str(tournament['tournament_time']) if tournament['tournament_time'] else 'N/A',
                    'teams': teams,
                    'bracket': bracket,
                    'winner': winner or tournament.get('winner') or 'TBD',
                    'status': tournament['status'],
                    'created': str(tournament['created_at']),
                    'saved_to_db': True
                }
                self.scheduled_tournaments.append(tournament_data)

            self.refresh_tournament_list()
            if tournaments:
                self.show_status(f"✅ Loaded {len(tournaments)} tournaments from database", "success")
        except Exception as e:
            self.show_status(f"⚠️ Error loading tournaments: {str(e)}", "warning")
            self.scheduled_tournaments = []

    def view_bracket(self):
        """View tournament bracket"""
        selection = self.tournament_tree.selection()
        if not selection:
            self.show_status("❌ Please select a tournament", "error")
            return

        item = self.tournament_tree.item(selection[0])
        tournament_name = item['values'][0]

        tournament = next((t for t in self.scheduled_tournaments if t['name'] == tournament_name), None)
        if tournament:
            # Check if any scores have been entered
            bracket = tournament.get('bracket', {})
            has_scores = False
            for round_key in bracket:
                if round_key.startswith('round_'):
                    matches = bracket.get(round_key, []) or []
                    for match in matches:
                        if match.get('score_a', 0) > 0 or match.get('score_b', 0) > 0:
                            has_scores = True
                            break

            if not has_scores:
                messagebox.showinfo("Tournament Bracket",
                    f"Tournament '{tournament_name}' is set up but no scores have been entered yet.\n\n"
                    "Go to 'Edit Scores' to enter match scores and the bracket will auto-advance!")

            self.launch_tournament_bracket(tournament)

    def launch_tournament_bracket(self, tournament):
        """Launch tournament bracket visualization without JSON files"""
        try:
            # Import and launch bracket directly
            import threading
            import copy

            def launch_bracket():
                import sys
                import os
                parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                if parent_dir not in sys.path:
                    sys.path.insert(0, parent_dir)

                # Always pass a clean, deserialized bracket so UI shows latest scores
                clean_tournament = copy.deepcopy(tournament)
                bracket_raw = clean_tournament.get('bracket')

                # Bracket may be serialized text if loaded directly from DB
                if isinstance(bracket_raw, str):
                    try:
                        clean_tournament['bracket'] = self.data_manager._deserialize_bracket(bracket_raw) if self.data_manager else {}
                    except Exception:
                        clean_tournament['bracket'] = {}

                # If bracket is missing but bracket_data exists, try to hydrate it
                if not clean_tournament.get('bracket') and clean_tournament.get('bracket_data'):
                    try:
                        clean_tournament['bracket'] = self.data_manager._deserialize_bracket(clean_tournament.get('bracket_data')) if self.data_manager else {}
                    except Exception:
                        clean_tournament['bracket'] = {}

                # Ensure winner inside bracket stays in sync with top-level value
                if isinstance(clean_tournament.get('bracket'), dict):
                    if clean_tournament.get('winner') and not clean_tournament['bracket'].get('winner'):
                        clean_tournament['bracket']['winner'] = clean_tournament['winner']

                from tournament_bracket import TournamentApp
                bracket_app = TournamentApp(tournament_data=clean_tournament)
                bracket_app.mainloop()

            # Launch in separate thread
            thread = threading.Thread(target=launch_bracket)
            thread.daemon = True
            thread.start()

        except Exception as e:
            messagebox.showerror("Launch Error", f"Failed to launch bracket: {str(e)}")

    def show_round_winners(self):
        """Display current winners per round in a dialog."""
        selection = self.tournament_tree.selection()
        if not selection:
            self.show_status("❌ Please select a tournament", "error")
            return

        item = self.tournament_tree.item(selection[0])
        name = item['values'][0]
        tournament = next((t for t in self.scheduled_tournaments if t['name'] == name), None)
        if not tournament:
            self.show_status("❌ Tournament not found", "error")
            return

        winners = self.compute_round_winners(tournament)
        if not winners:
            messagebox.showinfo("Round Winners", "No winners decided yet. Enter scores first.")
            return

        dlg = tk.Toplevel(self)
        dlg.title(f"Winners - {name}")
        dlg.configure(bg="#1e2238")

        tk.Label(dlg, text="Round Winners", bg="#1e2238", fg="#f8fafc", font=("Segoe UI", 12, "bold")).pack(padx=16, pady=(12, 6))

        body = tk.Frame(dlg, bg="#1e2238")
        body.pack(fill=tk.BOTH, expand=True, padx=16, pady=(0, 12))

        for key, val in sorted(winners.items(), key=lambda kv: (kv[0] != 'champion', kv[0])):
            label = "Champion" if key == 'champion' else key.replace('_', ' ').title()
            tk.Label(body, text=f"{label}: {val}", bg="#1e2238", fg="#cbd5e1", font=("Segoe UI", 10, "bold")).pack(anchor='w', pady=2)

        tk.Button(dlg, text="Close", command=dlg.destroy, bg="#475569", fg="white", font=("Segoe UI", 10, "bold"), bd=0, padx=12, pady=6, cursor="hand2").pack(pady=(4, 12))

    def show_champion_dialog(self, tournament_name, champion):
        """Show celebration dialog when tournament has a champion"""
        dlg = tk.Toplevel(self)
        dlg.title("🏆 Tournament Champion!")
        dlg.geometry("400x250")
        dlg.configure(bg="#1e2238")
        dlg.transient(self)
        dlg.grab_set()

        # Celebration message
        tk.Label(dlg, text="🏆 TOURNAMENT COMPLETE! 🏆", bg="#1e2238", fg="#22c55e",
                font=("Segoe UI", 14, "bold")).pack(pady=(20, 10))

        tk.Label(dlg, text=tournament_name, bg="#1e2238", fg="#f8fafc",
                font=("Segoe UI", 12, "bold")).pack(pady=5)

        # Champion name
        tk.Label(dlg, text="Champion:", bg="#1e2238", fg="#cbd5e1",
                font=("Segoe UI", 11)).pack(pady=(15, 5))

        tk.Label(dlg, text=champion, bg="#1e2238", fg="#fbbf24",
                font=("Segoe UI", 16, "bold")).pack(pady=(0, 20))

        # Close button
        tk.Button(dlg, text="✓ Close", command=dlg.destroy, bg="#22c55e", fg="white",
                 font=("Segoe UI", 11, "bold"), bd=0, padx=20, pady=8, cursor="hand2").pack(pady=(10, 20))

    def delete_tournament(self):
        """Delete the selected tournament"""
        selection = self.tournament_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a tournament to delete")
            return

        item = self.tournament_tree.item(selection[0])
        tournament_name = item['values'][0]

        if messagebox.askyesno("Confirm Delete", f"Delete tournament '{tournament_name}'?\n\nThis cannot be undone."):
            try:
                tournament = next((t for t in self.scheduled_tournaments if t['name'] == tournament_name), None)
                if tournament and tournament.get('id') and tournament.get('saved_to_db'):
                    if self.data_manager.delete_tournament(tournament['id']):
                        self.scheduled_tournaments.remove(tournament)
                        self.refresh_tournament_list()
                        messagebox.showinfo("Success", f"Tournament '{tournament_name}' deleted")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete: {str(e)}")

    def delete_all_tournaments(self):
        """Delete all tournaments with confirmation"""
        if not self.scheduled_tournaments:
            messagebox.showwarning("No Tournaments", "No tournaments to delete")
            return

        count = len(self.scheduled_tournaments)
        if messagebox.askyesno(
            "Confirm Delete All",
            f"Delete all {count} tournaments?\n\nThis action cannot be undone."
        ):
            try:
                # Delete from database
                deleted_count = 0
                for tournament in self.scheduled_tournaments:
                    if tournament.get('saved_to_db') and tournament.get('id'):
                        if self.data_manager.delete_tournament(tournament['id']):
                            deleted_count += 1

                # Clear memory
                self.scheduled_tournaments = []
                self.refresh_tournament_list()

                messagebox.showinfo("Success", f"Deleted {deleted_count} tournaments")

            except Exception as e:
                messagebox.showerror("Error", f"Error deleting tournaments: {str(e)}")

    def build_next_rounds(self, tournament):
        """Generate next-round pairings from winners so brackets advance automatically."""
        bracket = tournament.get('bracket') or {}
        if 'round_1' not in bracket:
            return False

        round_index = 1
        progress_made = False

        while True:
            current_key = f"round_{round_index}"
            matches = bracket.get(current_key, [])
            if not matches:
                break

            winners = []
            for match in matches:
                score_a = match.get('score_a', 0)
                score_b = match.get('score_b', 0)
                if score_a > score_b:
                    winners.append(match.get('team_a'))
                elif score_b > score_a:
                    winners.append(match.get('team_b'))
                else:
                    # tie or unset score; cannot advance
                    pass

            # If no winners yet, stop
            if not winners:
                break

            # If single winner, set champion and stop
            if len(winners) == 1:
                bracket['winner'] = winners[0]
                progress_made = True
                break

            next_key = f"round_{round_index + 1}"

            # If the next round already exists with matches, don't overwrite it; advance to process deeper rounds
            existing_next_round = bracket.get(next_key, []) or []
            if existing_next_round:
                round_index += 1
                continue

            # Build next round pairings from winners
            next_round = []
            for i in range(0, len(winners), 2):
                if i + 1 < len(winners):
                    next_round.append({
                        'team_a': winners[i],
                        'team_b': winners[i + 1],
                        'score_a': 0,
                        'score_b': 0
                    })
            if next_round:
                bracket[next_key] = next_round
                progress_made = True
                round_index += 1
                continue
            break

        tournament['bracket'] = bracket
        if bracket.get('winner'):
            tournament['winner'] = bracket['winner']
        return progress_made

    def advance_bracket(self):
        """Manual action to advance to next rounds after scores are set."""
        selection = self.tournament_tree.selection()
        if not selection:
            self.show_status("❌ Please select a tournament", "error")
            return

        item = self.tournament_tree.item(selection[0])
        name = item['values'][0]
        tournament = next((t for t in self.scheduled_tournaments if t['name'] == name), None)
        if not tournament:
            self.show_status("❌ Tournament not found", "error")
            return

        progressed = self.build_next_rounds(tournament)
        if progressed:
            tournament['winner'] = tournament.get('winner') or self.pick_winner(tournament)
            self._persist_status(tournament)
            self.refresh_tournament_list()
            if tournament.get('winner'):
                self.show_status(f"🏆 '{name}' advanced. Champion: {tournament['winner']}", "success")
            else:
                self.show_status(f"➡️ '{name}' advanced to next round", "success")
        else:
            self.show_status("ℹ️ No advancement possible (need scores)", "info")
