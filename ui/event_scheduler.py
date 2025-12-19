import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
from database.interfaces import IDataManager
from config.settings import THEME_CONFIG, LEAGUE_OPTIONS
import tkcalendar


class EventScheduler(tk.Frame):
    """Event scheduling interface - view, create, edit, and manage events."""

    def __init__(self, parent, data_manager: IDataManager, current_user: dict):
        super().__init__(parent)
        self.data_manager = data_manager
        self.current_user = current_user
        self.event_id_map = {}  # Maps tree item IDs to event IDs

        self.configure(bg=THEME_CONFIG["bg_primary"])
        self._build_ui()
        self.refresh_events()

    def _build_ui(self):
        # Header
        header = tk.Label(
            self, text="📅 Event Scheduler", fg=THEME_CONFIG["accent"], bg=THEME_CONFIG["bg_primary"],
            font=("Segoe UI", 24, "bold"))
        header.pack(pady=20)

        # Filter and Action Bar
        filter_frame = tk.Frame(self, bg=THEME_CONFIG["bg_secondary"])
        filter_frame.pack(fill=tk.X, padx=20, pady=10)

        # Filter controls
        tk.Label(filter_frame, text="Filter by League:", fg=THEME_CONFIG["text_primary"],
                 bg=THEME_CONFIG["bg_secondary"]).pack(side=tk.LEFT, padx=5)
        self.league_var = tk.StringVar(value="All")
        self.league_combo = ttk.Combobox(
            filter_frame, textvariable=self.league_var, state="readonly", width=20)
        self.league_combo.pack(side=tk.LEFT, padx=5)
        self.league_combo.bind("<<ComboboxSelected>>",
                               lambda e: self.refresh_events())

        tk.Label(filter_frame, text="Status:", fg=THEME_CONFIG["text_primary"],
                 bg=THEME_CONFIG["bg_secondary"]).pack(side=tk.LEFT, padx=5)
        self.status_var = tk.StringVar(value="All")
        status_combo = ttk.Combobox(
            filter_frame, textvariable=self.status_var,
            values=["All", "scheduled", "in_progress",
                    "completed", "postponed", "cancelled"],
            state="readonly", width=15)
        status_combo.pack(side=tk.LEFT, padx=5)
        status_combo.bind("<<ComboboxSelected>>",
                          lambda e: self.refresh_events())

        ttk.Button(filter_frame, text="➕ Add Event",
                   command=self.open_add_event_dialog).pack(side=tk.RIGHT, padx=5)
        ttk.Button(filter_frame, text="📋 Bulk Actions",
                   command=self.show_bulk_actions).pack(side=tk.RIGHT, padx=5)
        ttk.Button(filter_frame, text="🔄 Refresh",
                   command=self.refresh_events).pack(side=tk.RIGHT, padx=5)

        # Events table
        table_frame = tk.Frame(self, bg=THEME_CONFIG["bg_primary"])
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # Treeview with scrollbar
        scrollbar = ttk.Scrollbar(table_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.tree = ttk.Treeview(
            table_frame, height=15,
            columns=("Select", "Date", "Time", "League", "Home",
                     "Away", "Venue", "Status"),
            show="headings",
            yscrollcommand=scrollbar.set)

        scrollbar.config(command=self.tree.yview)

        self.tree.column("Select", width=50, anchor="center")
        self.tree.column("Date", width=100)
        self.tree.column("Time", width=80)
        self.tree.column("League", width=100)
        self.tree.column("Home", width=120)
        self.tree.column("Away", width=120)
        self.tree.column("Venue", width=120)
        self.tree.column("Status", width=100)

        self.tree.heading("Select", text="☐ Select")
        for col in ("Date", "Time", "League", "Home", "Away", "Venue", "Status"):
            self.tree.heading(col, text=col)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.tree.bind("<Double-1>", self.on_event_double_click)
        self.tree.bind("<Button-1>", self.on_tree_click)
        
        # Track selected items
        self.selected_items = set()

        # Action buttons frame
        action_frame = tk.Frame(self, bg=THEME_CONFIG["bg_primary"])
        action_frame.pack(fill=tk.X, padx=20, pady=10)

        ttk.Button(action_frame, text="✏️ Edit Selected",
                   command=self.edit_selected_event).pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="🗑️ Delete Selected",
                   command=self.delete_selected_events).pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="▶️ Mark In Progress",
                   command=self.mark_in_progress).pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="✅ Mark Completed",
                   command=self.mark_completed).pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="⏸️ Mark Postponed",
                   command=self.mark_postponed).pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="❌ Cancel Event",
                   command=self.mark_cancelled).pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="📅 Reschedule",
                   command=self.reschedule_event).pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="📋 Duplicate",
                   command=self.duplicate_event).pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="📊 View Details",
                   command=self.view_event_details).pack(side=tk.LEFT, padx=5)

        # Load leagues for filter
        self.load_leagues()

    def load_leagues(self):
        """Load available leagues into filter combo."""
        try:
            leagues = self.data_manager.fetch_leagues()
            league_names = [l['name'] for l in leagues]
        except:
            # Fallback to LEAGUE_OPTIONS if database fails
            league_names = LEAGUE_OPTIONS

        self.league_combo['values'] = ["All"] + league_names

    def refresh_events(self):
        """Refresh the event list based on filters."""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)

        self.event_id_map.clear()

        # Build filter parameters
        league_filter = None
        if self.league_var.get() != "All":
            leagues = self.data_manager.fetch_leagues()
            for l in leagues:
                if l['name'] == self.league_var.get():
                    league_filter = l['id']
                    break

        status_filter = None if self.status_var.get() == "All" else self.status_var.get()

        # Fetch events
        events = self.data_manager.fetch_events(
            league_id=league_filter, status=status_filter)

        # Add to table
        for event in events:
            status_color = self._get_status_color(event['status'])

            # Format time properly
            if isinstance(event['start_time'], str):
                time_str = event['start_time']
            elif hasattr(event['start_time'], 'strftime'):
                time_str = event['start_time'].strftime("%H:%M")
            else:
                time_str = str(event['start_time'])

            # Format date properly
            if isinstance(event['event_date'], str):
                date_str = event['event_date']
            elif hasattr(event['event_date'], 'strftime'):
                date_str = event['event_date'].strftime("%Y-%m-%d")
            else:
                date_str = str(event['event_date'])

            item_id = self.tree.insert("", "end", values=(
                "☐",  # Checkbox
                date_str,
                time_str,
                event['league_name'],
                event['home_team_name'],
                event['away_team_name'],
                event['venue'] or "-",
                event['status']
            ), tags=(status_color,))

            # Map tree item to event ID
            self.event_id_map[item_id] = event['id']

        # Configure row colors
        self.tree.tag_configure("scheduled", foreground="white")
        self.tree.tag_configure("in_progress", foreground="#FFD700")
        self.tree.tag_configure("completed", foreground="#00DD00")
        self.tree.tag_configure("postponed", foreground="#FFA500")
        self.tree.tag_configure("cancelled", foreground="#FF6347")

    def _get_status_color(self, status):
        """Get color tag for status."""
        return {
            "scheduled": "scheduled",
            "in_progress": "in_progress",
            "completed": "completed",
            "postponed": "postponed",
            "cancelled": "cancelled"
        }.get(status, "scheduled")

    def on_tree_click(self, event):
        """Handle single click on tree - toggle checkbox."""
        region = self.tree.identify_region(event.x, event.y)
        if region == "cell":
            column = self.tree.identify_column(event.x)
            item = self.tree.identify_row(event.y)
            
            if column == "#1" and item:  # Select column
                if item in self.selected_items:
                    self.selected_items.remove(item)
                    values = list(self.tree.item(item, "values"))
                    values[0] = "☐"
                    self.tree.item(item, values=values)
                else:
                    self.selected_items.add(item)
                    values = list(self.tree.item(item, "values"))
                    values[0] = "☑"
                    self.tree.item(item, values=values)
    
    def on_event_double_click(self, event):
        """Handle double-click on event."""
        column = self.tree.identify_column(event.x)
        if column != "#1":  # Not the checkbox column
            self.edit_selected_event()

    def get_selected_event_id(self):
        """Get the event ID of the currently selected item."""
        selection = self.tree.selection()
        if not selection:
            return None

        item_id = selection[0]
        return self.event_id_map.get(item_id)

    def open_add_event_dialog(self):
        """Open dialog to add a new event."""
        dialog = tk.Toplevel(self)
        dialog.title("Add Event")
        dialog.geometry("500x650")
        dialog.configure(bg=THEME_CONFIG["bg_secondary"])

        # Center dialog on parent
        dialog.update_idletasks()
        x = self.winfo_rootx() + (self.winfo_width() // 2) - (500 // 2)
        y = self.winfo_rooty() + (self.winfo_height() // 2) - (650 // 2)
        dialog.geometry(f"+{x}+{y}")

        # Form fields
        tk.Label(dialog, text="Event Details", fg=THEME_CONFIG["accent"], bg=THEME_CONFIG["bg_secondary"],
                 font=("Segoe UI", 14, "bold")).pack(pady=10)
        
        # Help info
        info_frame = tk.Frame(dialog, bg="#10b981", relief="flat")
        info_frame.pack(fill=tk.X, padx=20, pady=(0, 10))
        tk.Label(info_frame, text="💡 Tip: Don't worry if league/team doesn't exist - we'll create it automatically!",
                 bg="#10b981", fg="white", font=("Segoe UI", 9), wraplength=420).pack(pady=8, padx=10)

        # League
        tk.Label(dialog, text="League:*", fg=THEME_CONFIG["text_primary"], bg=THEME_CONFIG["bg_secondary"]).pack(
            anchor="w", padx=20, pady=(10, 2))
        tk.Label(dialog, text="(Select existing or type new league name)", fg=THEME_CONFIG["text_secondary"],
                 bg=THEME_CONFIG["bg_secondary"], font=("Segoe UI", 8)).pack(anchor="w", padx=20, pady=(0, 2))
        try:
            leagues = self.data_manager.fetch_leagues()
            league_names = [l['name'] for l in leagues]
            # Merge with LEAGUE_OPTIONS from settings (remove duplicates)
            all_leagues = list(set(league_names + LEAGUE_OPTIONS))
            all_leagues.sort()
        except:
            # Fallback to LEAGUE_OPTIONS from settings
            all_leagues = LEAGUE_OPTIONS
        league_var = tk.StringVar()
        league_combo = ttk.Combobox(
            dialog, textvariable=league_var, values=all_leagues, state="normal", width=40)
        league_combo.pack(anchor="w", padx=20, pady=5)

        # Sport
        tk.Label(dialog, text="Sport:*", fg=THEME_CONFIG["text_primary"], bg=THEME_CONFIG["bg_secondary"]).pack(
            anchor="w", padx=20, pady=(10, 2))
        sports = self.data_manager.fetch_sports()
        sport_names = [s['name'] for s in sports]
        sport_var = tk.StringVar()
        sport_combo = ttk.Combobox(
            dialog, textvariable=sport_var, values=sport_names, state="readonly", width=40)
        sport_combo.pack(anchor="w", padx=20, pady=5)

        # Home Team
        tk.Label(dialog, text="Home Team:*", fg=THEME_CONFIG["text_primary"], bg=THEME_CONFIG["bg_secondary"]).pack(
            anchor="w", padx=20, pady=(10, 2))
        tk.Label(dialog, text="(Select existing or type new team name - will be created automatically)", fg=THEME_CONFIG["text_secondary"], bg=THEME_CONFIG["bg_secondary"],
                 font=("Segoe UI", 8)).pack(anchor="w", padx=20, pady=(0, 5))
        home_var = tk.StringVar()
        home_combo = ttk.Combobox(
            dialog, textvariable=home_var, state="normal", width=40)
        home_combo.pack(anchor="w", padx=20, pady=5)

        # Away Team
        tk.Label(dialog, text="Away Team:*", fg=THEME_CONFIG["text_primary"], bg=THEME_CONFIG["bg_secondary"]).pack(
            anchor="w", padx=20, pady=(10, 2))
        tk.Label(dialog, text="(Select existing or type new team name - will be created automatically)", fg=THEME_CONFIG["text_secondary"], bg=THEME_CONFIG["bg_secondary"],
                 font=("Segoe UI", 8)).pack(anchor="w", padx=20, pady=(0, 5))
        away_var = tk.StringVar()
        away_combo = ttk.Combobox(
            dialog, textvariable=away_var, state="normal", width=40)
        away_combo.pack(anchor="w", padx=20, pady=5)

        # Update team options when sport changes
        def update_teams(*args):
            sport_name = sport_var.get()
            if sport_name:
                sports = self.data_manager.fetch_sports()
                for s in sports:
                    if s['name'] == sport_name:
                        teams = self.data_manager.fetch_teams(sport_id=s['id'])
                        team_names = [t['name'] for t in teams]
                        home_combo['values'] = team_names
                        away_combo['values'] = team_names
                        break

        sport_var.trace("w", update_teams)

        # Date
        tk.Label(dialog, text="Date (YYYY-MM-DD):*", fg=THEME_CONFIG["text_primary"], bg=THEME_CONFIG["bg_secondary"]).pack(
            anchor="w", padx=20, pady=(10, 2))
        date_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        tk.Entry(dialog, textvariable=date_var, width=42).pack(
            anchor="w", padx=20, pady=5)

        # Start Time (Philippine 12-hour format)
        tk.Label(dialog, text="Start Time:*", fg=THEME_CONFIG["text_primary"],
                 bg=THEME_CONFIG["bg_secondary"]).pack(anchor="w", padx=20, pady=(10, 2))
        
        time_frame = tk.Frame(dialog, bg=THEME_CONFIG["bg_secondary"])
        time_frame.pack(anchor="w", padx=20, pady=5)
        
        # Hour dropdown (1-12)
        tk.Label(time_frame, text="Hour:", fg=THEME_CONFIG["text_primary"],
                 bg=THEME_CONFIG["bg_secondary"]).pack(side=tk.LEFT, padx=(0, 5))
        hour_var = tk.StringVar(value="3")
        hour_combo = ttk.Combobox(time_frame, textvariable=hour_var,
                                  values=[str(i) for i in range(1, 13)],
                                  state="readonly", width=5)
        hour_combo.pack(side=tk.LEFT, padx=5)
        
        # Minute dropdown (00-59)
        tk.Label(time_frame, text="Minute:", fg=THEME_CONFIG["text_primary"],
                 bg=THEME_CONFIG["bg_secondary"]).pack(side=tk.LEFT, padx=(10, 5))
        minute_var = tk.StringVar(value="00")
        minute_combo = ttk.Combobox(time_frame, textvariable=minute_var,
                                    values=[f"{i:02d}" for i in range(0, 60, 5)],
                                    state="readonly", width=5)
        minute_combo.pack(side=tk.LEFT, padx=5)
        
        # AM/PM dropdown
        tk.Label(time_frame, text="Period:", fg=THEME_CONFIG["text_primary"],
                 bg=THEME_CONFIG["bg_secondary"]).pack(side=tk.LEFT, padx=(10, 5))
        period_var = tk.StringVar(value="PM")
        period_combo = ttk.Combobox(time_frame, textvariable=period_var,
                                    values=["AM", "PM"],
                                    state="readonly", width=5)
        period_combo.pack(side=tk.LEFT, padx=5)
        
        tk.Label(dialog, text="(Philippine Time - 12-hour format)",
                 fg=THEME_CONFIG["text_secondary"], bg=THEME_CONFIG["bg_secondary"],
                 font=("Segoe UI", 8)).pack(anchor="w", padx=20, pady=(0, 5))

        # Venue
        tk.Label(dialog, text="Venue:", fg=THEME_CONFIG["text_primary"], bg=THEME_CONFIG["bg_secondary"]).pack(
            anchor="w", padx=20, pady=(10, 2))
        tk.Label(dialog, text="(Optional - Select from list or enter custom venue)", fg=THEME_CONFIG["text_secondary"], bg=THEME_CONFIG["bg_secondary"],
                 font=("Segoe UI", 8)).pack(anchor="w", padx=20, pady=(0, 5))
        venue_var = tk.StringVar()

        # Get common venues from database or provide defaults
        try:
            all_events = self.data_manager.fetch_events()
            existing_venues = sorted(
                set([e['venue'] for e in all_events if e['venue']]))
            venue_list = existing_venues[:10] if existing_venues else [
                "Stadium", "Arena", "Field"]
        except:
            venue_list = ["Stadium", "Arena", "Field"]

        venue_combo = ttk.Combobox(
            dialog, textvariable=venue_var, values=venue_list, state="normal", width=40)
        venue_combo.pack(anchor="w", padx=20, pady=5)

        # Notes
        tk.Label(dialog, text="Notes:", fg=THEME_CONFIG["text_primary"], bg=THEME_CONFIG["bg_secondary"]).pack(
            anchor="w", padx=20, pady=(10, 2))
        notes_var = tk.StringVar()
        tk.Entry(dialog, textvariable=notes_var, width=42).pack(
            anchor="w", padx=20, pady=5)

        def save_event():
            try:
                league_name = league_var.get()
                sport_name = sport_var.get()
                home_team = home_var.get()
                away_team = away_var.get()
                event_date = date_var.get()
                venue = venue_var.get()
                notes = notes_var.get()

                # Validation
                if not all([league_name, sport_name, home_team, away_team, event_date]):
                    messagebox.showwarning(
                        "⚠️ Incomplete Form",
                        "Please fill all required fields (marked with *).\n\n"
                        "Required:\n"
                        "• League\n"
                        "• Sport\n"
                        "• Home Team\n"
                        "• Away Team\n"
                        "• Date")
                    return

                # Validate date format
                try:
                    datetime.strptime(event_date, "%Y-%m-%d")
                except ValueError:
                    messagebox.showerror(
                        "❌ Invalid Date",
                        "Date must be in YYYY-MM-DD format.\n\n"
                        "Example: 2025-12-15")
                    return

                # Convert 12-hour to 24-hour format
                try:
                    hour = int(hour_var.get())
                    minute = int(minute_var.get())
                    period = period_var.get()
                    
                    # Convert to 24-hour format
                    if period == "PM" and hour != 12:
                        hour += 12
                    elif period == "AM" and hour == 12:
                        hour = 0
                    
                    start_time = f"{hour:02d}:{minute:02d}"
                    
                    # Validate
                    datetime.strptime(start_time, "%H:%M")
                except ValueError:
                    messagebox.showerror(
                        "❌ Invalid Time",
                        "Please select valid time values.")
                    return

                # Check same teams
                if home_team.strip() == away_team.strip():
                    messagebox.showerror(
                        "❌ Invalid Teams",
                        "Home and Away teams cannot be the same team!\n\n"
                        "Please select different teams for home and away.")
                    return

                # Get sport ID
                sports = self.data_manager.fetch_sports()
                sport_id = next(
                    (s['id'] for s in sports if s['name'] == sport_name), None)

                if not sport_id:
                    messagebox.showerror(
                        "Error", "Invalid sport selected.")
                    return

                # Get or create league
                leagues = self.data_manager.fetch_leagues()
                league_id = next(
                    (l['id'] for l in leagues if l['name'] == league_name), None)
                
                if not league_id:
                    # Auto-create league
                    league_obj = {
                        'name': league_name,
                        'sport_id': sport_id,
                        'season': datetime.now().strftime("%Y"),
                        'status': 'active',
                        'start_date': event_date,
                        'end_date': None,
                        'created_by': self.current_user['id']
                    }
                    if self.data_manager.add_league(league_obj):
                        leagues = self.data_manager.fetch_leagues()
                        league_id = next(
                            (l['id'] for l in leagues if l['name'] == league_name), None)
                        messagebox.showinfo("League Created", f"League '{league_name}' was automatically created.")
                    else:
                        messagebox.showerror("Error", "Failed to create league.")
                        return

                teams = self.data_manager.fetch_teams(sport_id=sport_id)

                # Try to find team by exact name match, or case-insensitive match
                home_id = None
                away_id = None

                for t in teams:
                    if t['name'] == home_team:
                        home_id = t['id']
                    if t['name'] == away_team:
                        away_id = t['id']

                # If not found with exact match, try case-insensitive
                if not home_id:
                    for t in teams:
                        if t['name'].lower() == home_team.lower():
                            home_id = t['id']
                            break

                if not away_id:
                    for t in teams:
                        if t['name'].lower() == away_team.lower():
                            away_id = t['id']
                            break

                # Validation: Check for scheduling conflicts
                all_events = self.data_manager.fetch_events()
                
                # Parse event date
                try:
                    new_event_date = datetime.strptime(event_date, "%Y-%m-%d").date()
                except:
                    new_event_date = None
                
                # Parse event time
                try:
                    new_event_time = datetime.strptime(start_time, "%H:%M").time()
                except:
                    new_event_time = None
                
                # 1. Check if date is in the past
                if new_event_date and new_event_date < datetime.now().date():
                    messagebox.showerror(
                        "❌ Date in Past",
                        f"Cannot schedule events in the past.\n\n"
                        f"Selected date: {event_date}\n"
                        f"Today's date: {datetime.now().date()}\n\n"
                        f"Please choose a current or future date.")
                    return
                
                for existing_event in all_events:
                    existing_date = str(existing_event['event_date'])
                    existing_time = str(existing_event['start_time'])
                    
                    # 2. Check duplicate match (same teams, same date)
                    if existing_date == event_date:
                        if ((existing_event['home_team_id'] == home_id and existing_event['away_team_id'] == away_id) or
                            (existing_event['home_team_id'] == away_id and existing_event['away_team_id'] == home_id)):
                            messagebox.showerror(
                                "❌ Duplicate Match",
                                f"This match is already scheduled on this date:\n\n"
                                f"{home_team} vs {away_team}\n"
                                f"Date: {event_date}\n"
                                f"Time: {existing_time}\n\n"
                                f"Please choose a different date or teams.")
                            return
                    
                    # 3. Check team conflict (same time)
                    if existing_date == event_date and existing_time == start_time:
                        if (existing_event['home_team_id'] == home_id or existing_event['away_team_id'] == home_id or
                            existing_event['home_team_id'] == away_id or existing_event['away_team_id'] == away_id):
                            messagebox.showerror(
                                "⚠️ Team Conflict",
                                f"Cannot schedule - team already playing at this time:\n\n"
                                f"Existing: {existing_event['home_team_name']} vs {existing_event['away_team_name']}\n"
                                f"Date: {existing_date}\n"
                                f"Time: {existing_time}\n\n"
                                f"Please choose a different time.")
                            return
                        
                        # 4. Check venue conflict (same venue, same time)
                        if venue and existing_event.get('venue') and venue.lower() == existing_event['venue'].lower():
                            messagebox.showerror(
                                "⚠️ Venue Conflict",
                                f"Venue '{venue}' is already booked at this time:\n\n"
                                f"Existing: {existing_event['home_team_name']} vs {existing_event['away_team_name']}\n"
                                f"Date: {existing_date}\n"
                                f"Time: {existing_time}\n\n"
                                f"Please choose a different venue or time.")
                            return
                
                # 5. Check team game frequency (max 3 games per day warning)
                if new_event_date:
                    home_games_today = sum(1 for e in all_events 
                                          if str(e['event_date']) == event_date and 
                                          (e['home_team_id'] == home_id or e['away_team_id'] == home_id))
                    away_games_today = sum(1 for e in all_events 
                                          if str(e['event_date']) == event_date and 
                                          (e['home_team_id'] == away_id or e['away_team_id'] == away_id))
                    
                    if home_games_today >= 2:
                        if not messagebox.askyesno(
                            "⚠️ Team Fatigue Warning",
                            f"{home_team} already has {home_games_today} game(s) scheduled on {event_date}.\n\n"
                            f"Scheduling multiple games per day may cause team fatigue.\n\n"
                            f"Do you want to continue anyway?"):
                            return
                    
                    if away_games_today >= 2:
                        if not messagebox.askyesno(
                            "⚠️ Team Fatigue Warning",
                            f"{away_team} already has {away_games_today} game(s) scheduled on {event_date}.\n\n"
                            f"Scheduling multiple games per day may cause team fatigue.\n\n"
                            f"Do you want to continue anyway?"):
                            return
                
                # 6. Check unrealistic time (too early or too late)
                if new_event_time:
                    hour = new_event_time.hour
                    if hour < 6 or hour >= 23:
                        if not messagebox.askyesno(
                            "⚠️ Unusual Time",
                            f"Event scheduled at {start_time} ({hour}:00).\n\n"
                            f"This is outside typical game hours (6:00 AM - 11:00 PM).\n\n"
                            f"Do you want to continue?"):
                            return
                
                # 7. Check weekend vs weekday for prime time
                if new_event_date and new_event_time:
                    weekday = new_event_date.weekday()
                    hour = new_event_time.hour
                    # Weekday (Mon-Fri) during work hours
                    if weekday < 5 and 9 <= hour < 17:
                        if not messagebox.askyesno(
                            "📅 Weekday Scheduling",
                            f"Event scheduled on a weekday at {start_time}.\n\n"
                            f"This is during typical work hours (9 AM - 5 PM).\n"
                            f"Attendance may be lower.\n\n"
                            f"Consider scheduling for evening or weekend.\n\n"
                            f"Continue anyway?"):
                            return
                
                # 8. Check if teams are from same sport
                home_team_sport = next((t['sport_id'] for t in teams if t['id'] == home_id), None)
                away_team_sport = next((t['sport_id'] for t in teams if t['id'] == away_id), None)
                if home_team_sport != away_team_sport:
                    messagebox.showerror(
                        "❌ Sport Mismatch",
                        f"Teams are from different sports!\n\n"
                        f"{home_team}: {next((s['name'] for s in sports if s['id'] == home_team_sport), 'Unknown')}\n"
                        f"{away_team}: {next((s['name'] for s in sports if s['id'] == away_team_sport), 'Unknown')}\n\n"
                        f"Both teams must be from the same sport.")
                    return
                
                # 9. Check if league sport matches team sport
                if sport_id != home_team_sport:
                    messagebox.showerror(
                        "❌ League-Team Mismatch",
                        f"League sport doesn't match team sport!\n\n"
                        f"League: {sport_name}\n"
                        f"Team: {next((s['name'] for s in sports if s['id'] == home_team_sport), 'Unknown')}\n\n"
                        f"Teams must belong to the league's sport.")
                    return
                
                # 10. Check event too far in future (more than 2 years)
                if new_event_date:
                    days_ahead = (new_event_date - datetime.now().date()).days
                    if days_ahead > 730:  # 2 years
                        if not messagebox.askyesno(
                            "⚠️ Far Future Event",
                            f"Event is scheduled {days_ahead} days in the future.\n\n"
                            f"Date: {event_date}\n\n"
                            f"Scheduling events more than 2 years ahead may be unreliable.\n\n"
                            f"Continue anyway?"):
                            return

                # Auto-create missing teams
                created_items = []
                if not home_id:
                    team_obj = {
                        'name': home_team,
                        'sport_id': sport_id,
                        'city': None,
                        'created_by': self.current_user['id']
                    }
                    if self.data_manager.add_team(team_obj):
                        teams = self.data_manager.fetch_teams(sport_id=sport_id)
                        home_id = next((t['id'] for t in teams if t['name'] == home_team), None)
                        created_items.append(f"Team: {home_team}")
                    else:
                        messagebox.showerror("Error", f"Failed to create team '{home_team}'.")
                        return
                
                if not away_id:
                    team_obj = {
                        'name': away_team,
                        'sport_id': sport_id,
                        'city': None,
                        'created_by': self.current_user['id']
                    }
                    if self.data_manager.add_team(team_obj):
                        teams = self.data_manager.fetch_teams(sport_id=sport_id)
                        away_id = next((t['id'] for t in teams if t['name'] == away_team), None)
                        created_items.append(f"Team: {away_team}")
                    else:
                        messagebox.showerror("Error", f"Failed to create team '{away_team}'.")
                        return

                event_obj = {
                    'league_id': league_id,
                    'sport_id': sport_id,
                    'home_team_id': home_id,
                    'away_team_id': away_id,
                    'event_date': event_date,
                    'start_time': start_time,
                    'venue': venue if venue else None,
                    'notes': notes if notes else None,
                    'created_by': self.current_user['id']
                }

                if self.data_manager.add_event(event_obj):
                    success_msg = f"✅ Event Created Successfully!\n\n"
                    success_msg += f"Match: {home_team} vs {away_team}\n"
                    success_msg += f"Date: {event_date} at {start_time}\n"
                    success_msg += f"League: {league_name}\n"
                    success_msg += f"Venue: {venue if venue else '(Not specified)'}\n"
                    
                    if 'created_items' in locals() and created_items:
                        success_msg += f"\n🆕 Auto-created:\n" + "\n".join([f"  • {item}" for item in created_items])
                    
                    messagebox.showinfo("Success", success_msg)
                    dialog.destroy()
                    self.refresh_events()
                else:
                    messagebox.showerror(
                        "❌ Creation Failed",
                        "Failed to create the event. Please try again or contact support.")
            except Exception as e:
                messagebox.showerror("Error", f"An error occurred: {str(e)}")

        # Button frame
        button_frame = tk.Frame(dialog, bg=THEME_CONFIG["bg_secondary"])
        button_frame.pack(pady=20)

        ttk.Button(button_frame, text="Save Event",
                   command=save_event).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancel",
                   command=dialog.destroy).pack(side=tk.LEFT, padx=5)
        
        # Grab focus after all widgets are added
        dialog.update()
        dialog.grab_set()

    def edit_selected_event(self):
        """Edit the selected event."""
        event_id = self.get_selected_event_id()
        if not event_id:
            messagebox.showwarning(
                "No Selection", "Please select an event to edit.")
            return

        # Fetch event details
        event = self.data_manager.fetch_event_by_id(event_id)
        if not event:
            messagebox.showerror("Error", "Event not found.")
            return

        # Open edit dialog
        dialog = tk.Toplevel(self)
        dialog.title("Edit Event")
        dialog.geometry("500x600")
        dialog.configure(bg=THEME_CONFIG["bg_secondary"])

        # Center dialog
        dialog.update_idletasks()
        x = self.winfo_rootx() + (self.winfo_width() // 2) - (500 // 2)
        y = self.winfo_rooty() + (self.winfo_height() // 2) - (600 // 2)
        dialog.geometry(f"+{x}+{y}")
        
        # Grab focus after dialog is positioned
        dialog.update()
        dialog.grab_set()

        tk.Label(dialog, text="Edit Event", fg=THEME_CONFIG["accent"], bg=THEME_CONFIG["bg_secondary"],
                 font=("Segoe UI", 14, "bold")).pack(pady=10)

        # Date
        tk.Label(dialog, text="Date (YYYY-MM-DD):", fg=THEME_CONFIG["text_primary"], bg=THEME_CONFIG["bg_secondary"]).pack(
            anchor="w", padx=20, pady=(10, 2))
        date_var = tk.StringVar(value=str(event['event_date']))
        tk.Entry(dialog, textvariable=date_var, width=42).pack(
            anchor="w", padx=20, pady=5)

        # Start Time
        tk.Label(dialog, text="Start Time (HH:MM):", fg=THEME_CONFIG["text_primary"],
                 bg=THEME_CONFIG["bg_secondary"]).pack(anchor="w", padx=20, pady=(10, 2))
        time_var = tk.StringVar(value=str(event['start_time']))
        tk.Entry(dialog, textvariable=time_var, width=42).pack(
            anchor="w", padx=20, pady=5)

        # Venue
        tk.Label(dialog, text="Venue:", fg=THEME_CONFIG["text_primary"], bg=THEME_CONFIG["bg_secondary"]).pack(
            anchor="w", padx=20, pady=(10, 2))
        venue_var = tk.StringVar(value=event['venue'] or "")

        # Get common venues from database
        try:
            all_events = self.data_manager.fetch_events()
            existing_venues = sorted(
                set([e['venue'] for e in all_events if e['venue']]))
            venue_list = existing_venues[:10] if existing_venues else [
                "Stadium", "Arena", "Field"]
        except:
            venue_list = ["Stadium", "Arena", "Field"]

        venue_combo = ttk.Combobox(
            dialog, textvariable=venue_var, values=venue_list, state="normal", width=40)
        venue_combo.pack(anchor="w", padx=20, pady=5)

        # Status
        tk.Label(dialog, text="Status:", fg=THEME_CONFIG["text_primary"], bg=THEME_CONFIG["bg_secondary"]).pack(
            anchor="w", padx=20, pady=(10, 2))
        status_var = tk.StringVar(value=event['status'])
        status_combo = ttk.Combobox(
            dialog, textvariable=status_var,
            values=["scheduled", "in_progress",
                    "completed", "postponed", "cancelled"],
            state="readonly", width=40)
        status_combo.pack(anchor="w", padx=20, pady=5)

        # Notes
        tk.Label(dialog, text="Notes:", fg=THEME_CONFIG["text_primary"], bg=THEME_CONFIG["bg_secondary"]).pack(
            anchor="w", padx=20, pady=(10, 2))
        notes_var = tk.StringVar(value=event['notes'] or "")
        tk.Entry(dialog, textvariable=notes_var, width=42).pack(
            anchor="w", padx=20, pady=5)

        def update_event():
            try:
                event_date = date_var.get()
                start_time = time_var.get()
                venue = venue_var.get()
                status = status_var.get()
                notes = notes_var.get()

                # Validation
                try:
                    datetime.strptime(event_date, "%Y-%m-%d")
                except ValueError:
                    messagebox.showerror(
                        "Invalid Date", "Date must be in YYYY-MM-DD format.")
                    return

                try:
                    datetime.strptime(start_time, "%H:%M")
                except ValueError:
                    messagebox.showerror(
                        "Invalid Time", "Time must be in HH:MM format.")
                    return

                event_obj = {
                    'event_date': event_date,
                    'start_time': start_time,
                    'venue': venue if venue else None,
                    'status': status,
                    'notes': notes if notes else None
                }

                if self.data_manager.update_event(event_id, event_obj, self.current_user['id']):
                    messagebox.showinfo(
                        "Success", "Event updated successfully!")
                    dialog.destroy()
                    self.refresh_events()
                else:
                    messagebox.showerror("Error", "Failed to update event.")
            except Exception as e:
                messagebox.showerror("Error", f"An error occurred: {str(e)}")

        button_frame = tk.Frame(dialog, bg=THEME_CONFIG["bg_secondary"])
        button_frame.pack(pady=20)

        ttk.Button(button_frame, text="Update Event",
                   command=update_event).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancel",
                   command=dialog.destroy).pack(side=tk.LEFT, padx=5)

    def delete_selected_events(self):
        """Delete the selected event(s)."""
        # Use checkbox selections
        if not self.selected_items:
            messagebox.showwarning(
                "No Selection", "Please select one or more events by clicking the checkbox.")
            return
        
        # Get event IDs for all selected items
        event_ids = [self.event_id_map.get(item_id) for item_id in self.selected_items]
        event_ids = [eid for eid in event_ids if eid is not None]
        
        if not event_ids:
            messagebox.showerror("Error", "No valid events selected.")
            return
        
        count = len(event_ids)
        
        # Confirmation
        if count == 1:
            msg = "Are you sure you want to delete this event?\n\nThis action cannot be undone."
        else:
            msg = f"Are you sure you want to delete {count} events?\n\nThis action cannot be undone."
        
        if not messagebox.askyesno("Confirm Delete", msg):
            return
        
        # Delete events
        deleted = 0
        failed = 0
        
        for event_id in event_ids:
            try:
                if self.data_manager.delete_event(event_id):
                    deleted += 1
                else:
                    failed += 1
            except Exception as e:
                failed += 1
                print(f"Error deleting event {event_id}: {e}")
        
        # Show result
        if failed > 0:
            messagebox.showwarning(
                "Partial Success",
                f"Deleted {deleted} event(s).\n"
                f"Failed to delete {failed} event(s).")
        else:
            if count == 1:
                messagebox.showinfo("Success", "Event deleted successfully!")
            else:
                messagebox.showinfo("Success", f"Successfully deleted {deleted} events!")
        
        # Clear selections
        self.selected_items.clear()
        self.refresh_events()

    def update_event_status(self, new_status: str, status_label: str):
        """Update the status of the selected event."""
        event_id = self.get_selected_event_id()
        if not event_id:
            messagebox.showwarning("No Selection", "Please select an event.")
            return

        try:
            if self.data_manager.update_event_status(event_id, new_status, self.current_user['id']):
                messagebox.showinfo(
                    "Success", f"Event marked as {status_label}!")
                self.refresh_events()
            else:
                messagebox.showerror(
                    "Error", f"Failed to update event status.")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")

    def mark_in_progress(self):
        """Mark selected event as in progress."""
        self.update_event_status('in_progress', 'in progress')

    def mark_completed(self):
        """Mark selected event as completed."""
        self.update_event_status('completed', 'completed')

    def mark_postponed(self):
        """Mark selected event as postponed."""
        self.update_event_status('postponed', 'postponed')

    def mark_cancelled(self):
        """Mark selected event as cancelled."""
        if not messagebox.askyesno("Confirm Cancellation",
                                   "Are you sure you want to cancel this event?"):
            return
        self.update_event_status('cancelled', 'cancelled')

    def reschedule_event(self):
        """Reschedule selected event to a new date/time."""
        event_id = self.get_selected_event_id()
        if not event_id:
            messagebox.showwarning("No Selection", "Please select an event to reschedule.")
            return

        event = self.data_manager.fetch_event_by_id(event_id)
        if not event:
            messagebox.showerror("Error", "Event not found.")
            return

        dialog = tk.Toplevel(self)
        dialog.title("Reschedule Event")
        dialog.geometry("450x350")
        dialog.configure(bg=THEME_CONFIG["bg_secondary"])

        tk.Label(dialog, text=f"Reschedule: {event['home_team_name']} vs {event['away_team_name']}",
                 fg=THEME_CONFIG["accent"], bg=THEME_CONFIG["bg_secondary"],
                 font=("Segoe UI", 12, "bold")).pack(pady=15)

        tk.Label(dialog, text=f"Current: {event['event_date']} at {event['start_time']}",
                 fg="white", bg=THEME_CONFIG["bg_secondary"]).pack(pady=5)

        tk.Label(dialog, text="New Date (YYYY-MM-DD):", fg="white",
                 bg=THEME_CONFIG["bg_secondary"]).pack(anchor="w", padx=30, pady=(20, 5))
        new_date_var = tk.StringVar(value=str(event['event_date']))
        tk.Entry(dialog, textvariable=new_date_var, width=30).pack(padx=30)

        tk.Label(dialog, text="New Time (HH:MM):", fg="white",
                 bg=THEME_CONFIG["bg_secondary"]).pack(anchor="w", padx=30, pady=(15, 5))
        new_time_var = tk.StringVar(value=str(event['start_time']))
        tk.Entry(dialog, textvariable=new_time_var, width=30).pack(padx=30)

        tk.Label(dialog, text="Reason for rescheduling:", fg="white",
                 bg=THEME_CONFIG["bg_secondary"]).pack(anchor="w", padx=30, pady=(15, 5))
        reason_var = tk.StringVar()
        tk.Entry(dialog, textvariable=reason_var, width=30).pack(padx=30)

        def save_reschedule():
            try:
                new_date = new_date_var.get()
                new_time = new_time_var.get()
                reason = reason_var.get()

                datetime.strptime(new_date, "%Y-%m-%d")
                datetime.strptime(new_time, "%H:%M")

                event_obj = {
                    'event_date': new_date,
                    'start_time': new_time,
                    'venue': event['venue'],
                    'status': 'scheduled',
                    'notes': f"{event['notes'] or ''} [Rescheduled: {reason}]".strip()
                }

                if self.data_manager.update_event(event_id, event_obj, self.current_user['id']):
                    messagebox.showinfo("Success", "Event rescheduled successfully!")
                    dialog.destroy()
                    self.refresh_events()
                else:
                    messagebox.showerror("Error", "Failed to reschedule event.")
            except ValueError:
                messagebox.showerror("Invalid Input", "Please enter valid date and time.")

        btn_frame = tk.Frame(dialog, bg=THEME_CONFIG["bg_secondary"])
        btn_frame.pack(pady=20)
        ttk.Button(btn_frame, text="Save", command=save_reschedule).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Cancel", command=dialog.destroy).pack(side=tk.LEFT, padx=5)
        
        # Grab focus after all widgets are added
        dialog.update()
        dialog.grab_set()

    def duplicate_event(self):
        """Duplicate selected event for quick scheduling."""
        event_id = self.get_selected_event_id()
        if not event_id:
            messagebox.showwarning("No Selection", "Please select an event to duplicate.")
            return

        event = self.data_manager.fetch_event_by_id(event_id)
        if not event:
            messagebox.showerror("Error", "Event not found.")
            return

        dialog = tk.Toplevel(self)
        dialog.title("Duplicate Event")
        dialog.geometry("450x300")
        dialog.configure(bg=THEME_CONFIG["bg_secondary"])

        tk.Label(dialog, text=f"Duplicate: {event['home_team_name']} vs {event['away_team_name']}",
                 fg=THEME_CONFIG["accent"], bg=THEME_CONFIG["bg_secondary"],
                 font=("Segoe UI", 12, "bold")).pack(pady=15)

        tk.Label(dialog, text="New Date (YYYY-MM-DD):", fg="white",
                 bg=THEME_CONFIG["bg_secondary"]).pack(anchor="w", padx=30, pady=(10, 5))
        new_date_var = tk.StringVar(value=(datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d"))
        tk.Entry(dialog, textvariable=new_date_var, width=30).pack(padx=30)

        tk.Label(dialog, text="New Time (HH:MM):", fg="white",
                 bg=THEME_CONFIG["bg_secondary"]).pack(anchor="w", padx=30, pady=(15, 5))
        new_time_var = tk.StringVar(value=str(event['start_time']))
        tk.Entry(dialog, textvariable=new_time_var, width=30).pack(padx=30)

        def save_duplicate():
            try:
                new_date = new_date_var.get()
                new_time = new_time_var.get()

                datetime.strptime(new_date, "%Y-%m-%d")
                datetime.strptime(new_time, "%H:%M")

                event_obj = {
                    'league_id': event['league_id'],
                    'sport_id': event['sport_id'],
                    'home_team_id': event['home_team_id'],
                    'away_team_id': event['away_team_id'],
                    'event_date': new_date,
                    'start_time': new_time,
                    'venue': event['venue'],
                    'notes': f"Duplicated from event on {event['event_date']}",
                    'created_by': self.current_user['id']
                }

                if self.data_manager.add_event(event_obj):
                    messagebox.showinfo("Success", "Event duplicated successfully!")
                    dialog.destroy()
                    self.refresh_events()
                else:
                    messagebox.showerror("Error", "Failed to duplicate event.")
            except ValueError:
                messagebox.showerror("Invalid Input", "Please enter valid date and time.")

        btn_frame = tk.Frame(dialog, bg=THEME_CONFIG["bg_secondary"])
        btn_frame.pack(pady=20)
        ttk.Button(btn_frame, text="Create", command=save_duplicate).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Cancel", command=dialog.destroy).pack(side=tk.LEFT, padx=5)
        
        # Grab focus after all widgets are added
        dialog.update()
        dialog.grab_set()

    def view_event_details(self):
        """View detailed information about selected event."""
        event_id = self.get_selected_event_id()
        if not event_id:
            messagebox.showwarning("No Selection", "Please select an event to view.")
            return

        event = self.data_manager.fetch_event_by_id(event_id)
        if not event:
            messagebox.showerror("Error", "Event not found.")
            return

        details = f"""
📅 EVENT DETAILS
{'='*50}

🏆 League: {event['league_name']} ({event['league_season']})
⚽ Sport: {event['sport_name']}

🏠 Home Team: {event['home_team_name']}
✈️  Away Team: {event['away_team_name']}

📆 Date: {event['event_date']}
🕐 Start Time: {event['start_time']}
🏟️  Venue: {event['venue'] or 'TBD'}

📊 Status: {event['status'].upper()}
📝 Notes: {event['notes'] or 'None'}

👤 Created by: {event.get('created_by_username', 'Unknown')}
🕒 Created at: {event['created_at']}
        """

        messagebox.showinfo("Event Details", details)

    def show_bulk_actions(self):
        """Show bulk actions menu."""
        dialog = tk.Toplevel(self)
        dialog.title("Bulk Actions")
        dialog.geometry("400x400")
        dialog.configure(bg=THEME_CONFIG["bg_secondary"])

        tk.Label(dialog, text="⚡ Bulk Actions", fg=THEME_CONFIG["accent"],
                 bg=THEME_CONFIG["bg_secondary"], font=("Segoe UI", 16, "bold")).pack(pady=20)

        ttk.Button(dialog, text="📅 Reschedule Multiple Events",
                   command=lambda: [dialog.destroy(), self.bulk_reschedule()]).pack(fill=tk.X, padx=30, pady=5)
        ttk.Button(dialog, text="✅ Mark Multiple as Completed",
                   command=lambda: [dialog.destroy(), self.bulk_mark_completed()]).pack(fill=tk.X, padx=30, pady=5)
        ttk.Button(dialog, text="❌ Cancel Multiple Events",
                   command=lambda: [dialog.destroy(), self.bulk_cancel()]).pack(fill=tk.X, padx=30, pady=5)
        ttk.Button(dialog, text="🗑️  Delete All Cancelled Events",
                   command=lambda: [dialog.destroy(), self.bulk_delete()]).pack(fill=tk.X, padx=30, pady=5)
        ttk.Button(dialog, text="🗑️  Delete Selected Events",
                   command=lambda: [dialog.destroy(), self.delete_selected_events()]).pack(fill=tk.X, padx=30, pady=5)
        ttk.Button(dialog, text="📊 Generate Report",
                   command=lambda: [dialog.destroy(), self.generate_report()]).pack(fill=tk.X, padx=30, pady=5)

        ttk.Button(dialog, text="Close", command=dialog.destroy).pack(pady=20)
        
        # Grab focus after all widgets are added
        dialog.update()
        dialog.grab_set()

    def bulk_reschedule(self):
        """Reschedule multiple events by date range."""
        messagebox.showinfo("Bulk Reschedule", "Select events by date range and reschedule them.\n\nFeature: Reschedule all events in a date range by adding days.")

    def bulk_mark_completed(self):
        """Mark multiple events as completed."""
        if messagebox.askyesno("Bulk Complete", "Mark all past events as completed?"):
            events = self.data_manager.fetch_events(status='scheduled')
            today = datetime.now().date()
            count = 0
            for event in events:
                event_date = event['event_date'] if isinstance(event['event_date'], datetime) else datetime.strptime(str(event['event_date']), "%Y-%m-%d").date()
                if event_date < today:
                    self.data_manager.update_event_status(event['id'], 'completed', self.current_user['id'])
                    count += 1
            messagebox.showinfo("Success", f"Marked {count} past events as completed!")
            self.refresh_events()

    def bulk_cancel(self):
        """Cancel multiple events."""
        messagebox.showinfo("Bulk Cancel", "Feature: Cancel all events for a specific league or date range.")

    def bulk_delete(self):
        """Delete multiple events."""
        events = self.data_manager.fetch_events(status='cancelled')
        count = len(events)
        
        if count == 0:
            messagebox.showinfo("No Events", "No cancelled events found to delete.")
            return
        
        if messagebox.askyesno(
            "Bulk Delete Confirmation",
            f"Are you sure you want to delete {count} cancelled event(s)?\n\n"
            f"This action cannot be undone!"):
            
            deleted = 0
            failed = 0
            
            for event in events:
                try:
                    if self.data_manager.delete_event(event['id']):
                        deleted += 1
                    else:
                        failed += 1
                except Exception as e:
                    failed += 1
                    print(f"Error deleting event {event['id']}: {e}")
            
            if failed > 0:
                messagebox.showwarning(
                    "Partial Success",
                    f"Deleted {deleted} event(s).\n"
                    f"Failed to delete {failed} event(s).")
            else:
                messagebox.showinfo(
                    "Success",
                    f"Successfully deleted {deleted} cancelled event(s)!")
            
            self.refresh_events()

    def generate_report(self):
        """Generate schedule report."""
        events = self.data_manager.fetch_events()
        report = f"""SCHEDULE REPORT
{'='*60}
Total Events: {len(events)}
Scheduled: {len([e for e in events if e['status'] == 'scheduled'])}
Completed: {len([e for e in events if e['status'] == 'completed'])}
Cancelled: {len([e for e in events if e['status'] == 'cancelled'])}
{'='*60}
        """
        messagebox.showinfo("Schedule Report", report)
