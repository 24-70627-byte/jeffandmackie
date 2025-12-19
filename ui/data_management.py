import tkinter as tk
from tkinter import ttk, messagebox
from database.interfaces import IDataManager
from config.settings import THEME_CONFIG
from datetime import datetime


class DataManagement(tk.Frame):
    """Data management interface - add/edit leagues, sports, and teams."""

    def __init__(self, parent, data_manager: IDataManager, current_user: dict):
        super().__init__(parent)
        self.data_manager = data_manager
        self.current_user = current_user
        self.configure(bg=THEME_CONFIG["bg_primary"])
        self._build_ui()

    def _build_ui(self):
        # Header
        header = tk.Label(
            self, text="⚙️ Data Management", fg=THEME_CONFIG["accent"], bg=THEME_CONFIG["bg_primary"],
            font=("Segoe UI", 24, "bold"))
        header.pack(pady=20)

        # Button frame
        btn_frame = tk.Frame(self, bg=THEME_CONFIG["bg_primary"])
        btn_frame.pack(pady=20)

        ttk.Button(btn_frame, text="➕ Add League", command=self.add_league_dialog).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="➕ Add Sport", command=self.add_sport_dialog).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="➕ Add Team", command=self.add_team_dialog).pack(side=tk.LEFT, padx=10)

        # Notebook for tabs
        notebook = ttk.Notebook(self)
        notebook.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # Leagues tab
        leagues_frame = tk.Frame(notebook, bg=THEME_CONFIG["bg_primary"])
        notebook.add(leagues_frame, text="Leagues")
        self._build_leagues_tab(leagues_frame)

        # Sports tab
        sports_frame = tk.Frame(notebook, bg=THEME_CONFIG["bg_primary"])
        notebook.add(sports_frame, text="Sports")
        self._build_sports_tab(sports_frame)

        # Teams tab
        teams_frame = tk.Frame(notebook, bg=THEME_CONFIG["bg_primary"])
        notebook.add(teams_frame, text="Teams")
        self._build_teams_tab(teams_frame)

    def _build_leagues_tab(self, parent):
        scrollbar = ttk.Scrollbar(parent)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.leagues_tree = ttk.Treeview(
            parent, columns=("Name", "Sport", "Season", "Status", "Start", "End"),
            show="headings", yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.leagues_tree.yview)

        for col in ("Name", "Sport", "Season", "Status", "Start", "End"):
            self.leagues_tree.heading(col, text=col)
            self.leagues_tree.column(col, width=120)

        self.leagues_tree.pack(fill=tk.BOTH, expand=True)
        self.refresh_leagues()

    def _build_sports_tab(self, parent):
        scrollbar = ttk.Scrollbar(parent)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.sports_tree = ttk.Treeview(
            parent, columns=("Name", "Description"),
            show="headings", yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.sports_tree.yview)

        self.sports_tree.heading("Name", text="Name")
        self.sports_tree.heading("Description", text="Description")
        self.sports_tree.column("Name", width=200)
        self.sports_tree.column("Description", width=400)

        self.sports_tree.pack(fill=tk.BOTH, expand=True)
        self.refresh_sports()

    def _build_teams_tab(self, parent):
        scrollbar = ttk.Scrollbar(parent)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.teams_tree = ttk.Treeview(
            parent, columns=("Name", "Sport", "City"),
            show="headings", yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.teams_tree.yview)

        for col in ("Name", "Sport", "City"):
            self.teams_tree.heading(col, text=col)
            self.teams_tree.column(col, width=200)

        self.teams_tree.pack(fill=tk.BOTH, expand=True)
        self.refresh_teams()

    def add_league_dialog(self):
        dialog = tk.Toplevel(self)
        dialog.title("Add League")
        dialog.geometry("450x500")
        dialog.configure(bg=THEME_CONFIG["bg_secondary"])
        dialog.grab_set()

        tk.Label(dialog, text="Add New League", fg=THEME_CONFIG["accent"],
                 bg=THEME_CONFIG["bg_secondary"], font=("Segoe UI", 14, "bold")).pack(pady=15)

        # Name
        tk.Label(dialog, text="League Name:*", fg=THEME_CONFIG["text_primary"],
                 bg=THEME_CONFIG["bg_secondary"]).pack(anchor="w", padx=20, pady=(10, 2))
        name_var = tk.StringVar()
        tk.Entry(dialog, textvariable=name_var, width=40).pack(padx=20, pady=5)

        # Sport
        tk.Label(dialog, text="Sport:*", fg=THEME_CONFIG["text_primary"],
                 bg=THEME_CONFIG["bg_secondary"]).pack(anchor="w", padx=20, pady=(10, 2))
        sports = self.data_manager.fetch_sports()
        sport_names = [s['name'] for s in sports]
        sport_var = tk.StringVar()
        ttk.Combobox(dialog, textvariable=sport_var, values=sport_names,
                     state="readonly", width=37).pack(padx=20, pady=5)

        # Season
        tk.Label(dialog, text="Season:*", fg=THEME_CONFIG["text_primary"],
                 bg=THEME_CONFIG["bg_secondary"]).pack(anchor="w", padx=20, pady=(10, 2))
        season_var = tk.StringVar(value=datetime.now().strftime("%Y"))
        tk.Entry(dialog, textvariable=season_var, width=40).pack(padx=20, pady=5)

        # Status
        tk.Label(dialog, text="Status:*", fg=THEME_CONFIG["text_primary"],
                 bg=THEME_CONFIG["bg_secondary"]).pack(anchor="w", padx=20, pady=(10, 2))
        status_var = tk.StringVar(value="active")
        ttk.Combobox(dialog, textvariable=status_var,
                     values=["upcoming", "active", "completed"],
                     state="readonly", width=37).pack(padx=20, pady=5)

        # Start Date
        tk.Label(dialog, text="Start Date (YYYY-MM-DD):", fg=THEME_CONFIG["text_primary"],
                 bg=THEME_CONFIG["bg_secondary"]).pack(anchor="w", padx=20, pady=(10, 2))
        start_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        tk.Entry(dialog, textvariable=start_var, width=40).pack(padx=20, pady=5)

        # End Date
        tk.Label(dialog, text="End Date (YYYY-MM-DD):", fg=THEME_CONFIG["text_primary"],
                 bg=THEME_CONFIG["bg_secondary"]).pack(anchor="w", padx=20, pady=(10, 2))
        end_var = tk.StringVar()
        tk.Entry(dialog, textvariable=end_var, width=40).pack(padx=20, pady=5)

        def save():
            name = name_var.get().strip()
            sport_name = sport_var.get()
            season = season_var.get().strip()
            status = status_var.get()
            start_date = start_var.get().strip()
            end_date = end_var.get().strip()

            if not all([name, sport_name, season]):
                messagebox.showwarning("Incomplete", "Please fill all required fields (*).")
                return

            sport_id = next((s['id'] for s in sports if s['name'] == sport_name), None)
            if not sport_id:
                messagebox.showerror("Error", "Invalid sport selected.")
                return

            league_obj = {
                'name': name,
                'sport_id': sport_id,
                'season': season,
                'status': status,
                'start_date': start_date if start_date else None,
                'end_date': end_date if end_date else None,
                'created_by': self.current_user['id']
            }

            if self.data_manager.add_league(league_obj):
                messagebox.showinfo("Success", f"League '{name}' added successfully!")
                dialog.destroy()
                self.refresh_leagues()
            else:
                messagebox.showerror("Error", "Failed to add league.")

        btn_frame = tk.Frame(dialog, bg=THEME_CONFIG["bg_secondary"])
        btn_frame.pack(pady=20)
        ttk.Button(btn_frame, text="Save", command=save).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Cancel", command=dialog.destroy).pack(side=tk.LEFT, padx=5)

    def add_sport_dialog(self):
        dialog = tk.Toplevel(self)
        dialog.title("Add Sport")
        dialog.geometry("450x300")
        dialog.configure(bg=THEME_CONFIG["bg_secondary"])
        dialog.grab_set()

        tk.Label(dialog, text="Add New Sport", fg=THEME_CONFIG["accent"],
                 bg=THEME_CONFIG["bg_secondary"], font=("Segoe UI", 14, "bold")).pack(pady=15)

        # Name
        tk.Label(dialog, text="Sport Name:*", fg=THEME_CONFIG["text_primary"],
                 bg=THEME_CONFIG["bg_secondary"]).pack(anchor="w", padx=20, pady=(10, 2))
        name_var = tk.StringVar()
        tk.Entry(dialog, textvariable=name_var, width=40).pack(padx=20, pady=5)

        # Description
        tk.Label(dialog, text="Description:", fg=THEME_CONFIG["text_primary"],
                 bg=THEME_CONFIG["bg_secondary"]).pack(anchor="w", padx=20, pady=(10, 2))
        desc_var = tk.StringVar()
        tk.Entry(dialog, textvariable=desc_var, width=40).pack(padx=20, pady=5)

        def save():
            name = name_var.get().strip()
            description = desc_var.get().strip()

            if not name:
                messagebox.showwarning("Incomplete", "Please enter sport name.")
                return

            if self.data_manager.add_sport(name, description):
                messagebox.showinfo("Success", f"Sport '{name}' added successfully!")
                dialog.destroy()
                self.refresh_sports()
            else:
                messagebox.showerror("Error", "Failed to add sport (may already exist).")

        btn_frame = tk.Frame(dialog, bg=THEME_CONFIG["bg_secondary"])
        btn_frame.pack(pady=20)
        ttk.Button(btn_frame, text="Save", command=save).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Cancel", command=dialog.destroy).pack(side=tk.LEFT, padx=5)

    def add_team_dialog(self):
        dialog = tk.Toplevel(self)
        dialog.title("Add Team")
        dialog.geometry("450x350")
        dialog.configure(bg=THEME_CONFIG["bg_secondary"])
        dialog.grab_set()

        tk.Label(dialog, text="Add New Team", fg=THEME_CONFIG["accent"],
                 bg=THEME_CONFIG["bg_secondary"], font=("Segoe UI", 14, "bold")).pack(pady=15)

        # Name
        tk.Label(dialog, text="Team Name:*", fg=THEME_CONFIG["text_primary"],
                 bg=THEME_CONFIG["bg_secondary"]).pack(anchor="w", padx=20, pady=(10, 2))
        name_var = tk.StringVar()
        tk.Entry(dialog, textvariable=name_var, width=40).pack(padx=20, pady=5)

        # Sport
        tk.Label(dialog, text="Sport:*", fg=THEME_CONFIG["text_primary"],
                 bg=THEME_CONFIG["bg_secondary"]).pack(anchor="w", padx=20, pady=(10, 2))
        sports = self.data_manager.fetch_sports()
        sport_names = [s['name'] for s in sports]
        sport_var = tk.StringVar()
        ttk.Combobox(dialog, textvariable=sport_var, values=sport_names,
                     state="readonly", width=37).pack(padx=20, pady=5)

        # City
        tk.Label(dialog, text="City:", fg=THEME_CONFIG["text_primary"],
                 bg=THEME_CONFIG["bg_secondary"]).pack(anchor="w", padx=20, pady=(10, 2))
        city_var = tk.StringVar()
        tk.Entry(dialog, textvariable=city_var, width=40).pack(padx=20, pady=5)

        def save():
            name = name_var.get().strip()
            sport_name = sport_var.get()
            city = city_var.get().strip()

            if not all([name, sport_name]):
                messagebox.showwarning("Incomplete", "Please fill all required fields (*).")
                return

            sport_id = next((s['id'] for s in sports if s['name'] == sport_name), None)
            if not sport_id:
                messagebox.showerror("Error", "Invalid sport selected.")
                return

            team_obj = {
                'name': name,
                'sport_id': sport_id,
                'city': city if city else None,
                'created_by': self.current_user['id']
            }

            if self.data_manager.add_team(team_obj):
                messagebox.showinfo("Success", f"Team '{name}' added successfully!")
                dialog.destroy()
                self.refresh_teams()
            else:
                messagebox.showerror("Error", "Failed to add team.")

        btn_frame = tk.Frame(dialog, bg=THEME_CONFIG["bg_secondary"])
        btn_frame.pack(pady=20)
        ttk.Button(btn_frame, text="Save", command=save).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Cancel", command=dialog.destroy).pack(side=tk.LEFT, padx=5)

    def refresh_leagues(self):
        for item in self.leagues_tree.get_children():
            self.leagues_tree.delete(item)
        
        leagues = self.data_manager.fetch_leagues()
        for league in leagues:
            self.leagues_tree.insert("", "end", values=(
                league['name'],
                league['sport_name'],
                league['season'],
                league['status'],
                league.get('start_date', '-'),
                league.get('end_date', '-')
            ))

    def refresh_sports(self):
        for item in self.sports_tree.get_children():
            self.sports_tree.delete(item)
        
        sports = self.data_manager.fetch_sports()
        for sport in sports:
            self.sports_tree.insert("", "end", values=(
                sport['name'],
                sport.get('description', '-')
            ))

    def refresh_teams(self):
        for item in self.teams_tree.get_children():
            self.teams_tree.delete(item)
        
        teams = self.data_manager.fetch_teams()
        for team in teams:
            self.teams_tree.insert("", "end", values=(
                team['name'],
                team['sport_name'],
                team.get('city', '-')
            ))
