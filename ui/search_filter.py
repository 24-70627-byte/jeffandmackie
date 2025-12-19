import tkinter as tk
from tkinter import ttk, messagebox
from database.interfaces import IDataManager
from datetime import date, datetime, timedelta, time
# amazonq-ignore-next-line
from tkcalendar import DateEntry


class SearchAndFilter(tk.Frame):
    """Advanced search and filtering module - find events with multiple criteria."""

    def __init__(self, parent, data_manager: IDataManager, current_user: dict):
        super().__init__(parent)
        self.data_manager = data_manager
        self.current_user = current_user
        self.configure(bg="#1e1e1e")

        self._build_ui()
        self.refresh_search()

    def _build_ui(self):
        """Build search interface."""
        # Header
        header = tk.Label(
            self, text="🔍 Search & Advanced Filtering", fg="#00acc1", bg="#1e1e1e",
            font=("Segoe UI", 24, "bold"))
        header.pack(pady=20)

        # Search Bar Frame
        search_frame = tk.Frame(self, bg="#252526")
        search_frame.pack(fill=tk.X, padx=20, pady=10)

        tk.Label(search_frame, text="Global Search:", fg="white",
                 bg="#252526").pack(side=tk.LEFT, padx=5)
        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *args: self.perform_search())

        search_entry = tk.Entry(
            search_frame, textvariable=self.search_var,
            width=50, font=("Segoe UI", 11), bg="#2a2a2a", fg="white",
            insertbackground="white")
        search_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        search_entry.bind("<Return>", lambda e: self.perform_search())

        ttk.Button(search_frame, text="Clear",
                   command=self.clear_search).pack(side=tk.LEFT, padx=5)

        # Filter Frame
        filter_frame = tk.LabelFrame(self, text="🎯 Filters", fg="#00acc1", bg="#252526",
                                     font=("Segoe UI", 11, "bold"), relief=tk.FLAT, borderwidth=2)
        filter_frame.pack(fill=tk.X, padx=20, pady=10)

        # Filters in a grid
        filters_grid = tk.Frame(filter_frame, bg="#252526")
        filters_grid.pack(fill=tk.X, padx=10, pady=10)

        # League filter
        tk.Label(filters_grid, text="League:", fg="white", bg="#252526").grid(
            row=0, column=0, padx=5, sticky="w")
        self.league_var = tk.StringVar(value="All Leagues")
        league_options = ["All Leagues"] + [l['name']
                                            for l in self.data_manager.fetch_leagues()]
        league_combo = ttk.Combobox(filters_grid, textvariable=self.league_var,
                                    values=league_options, state="readonly", width=20)
        league_combo.grid(row=0, column=1, padx=5)
        league_combo.bind("<<ComboboxSelected>>",
                          lambda e: self.perform_search())

        # Sport filter
        tk.Label(filters_grid, text="Sport:", fg="white", bg="#252526").grid(
            row=0, column=2, padx=5, sticky="w")
        self.sport_var = tk.StringVar(value="All Sports")
        sport_options = ["All Sports"] + [s['name']
                                          for s in self.data_manager.fetch_sports()]
        sport_combo = ttk.Combobox(filters_grid, textvariable=self.sport_var,
                                   values=sport_options, state="readonly", width=20)
        sport_combo.grid(row=0, column=3, padx=5)
        sport_combo.bind("<<ComboboxSelected>>",
                         lambda e: self.perform_search())

        # Status filter
        tk.Label(filters_grid, text="Status:", fg="white", bg="#252526").grid(
            row=1, column=0, padx=5, sticky="w")
        self.status_var = tk.StringVar(value="All Statuses")
        status_options = ["All Statuses", "scheduled",
                          "in_progress", "completed", "postponed", "cancelled"]
        status_combo = ttk.Combobox(filters_grid, textvariable=self.status_var,
                                    values=status_options, state="readonly", width=20)
        status_combo.grid(row=1, column=1, padx=5)
        status_combo.bind("<<ComboboxSelected>>",
                          lambda e: self.perform_search())

        # Venue filter
        tk.Label(filters_grid, text="Venue:", fg="white", bg="#252526").grid(
            row=1, column=2, padx=5, sticky="w")
        self.venue_var = tk.StringVar(value="All Venues")
        venues = ["All Venues"] + list(set([e['venue']
                                       for e in self.data_manager.fetch_events() if e['venue']]))
        venue_combo = ttk.Combobox(filters_grid, textvariable=self.venue_var,
                                   values=venues, state="readonly", width=20)
        venue_combo.grid(row=1, column=3, padx=5)
        venue_combo.bind("<<ComboboxSelected>>",
                         lambda e: self.perform_search())

        # Date Range Frame
        date_frame = tk.Frame(filter_frame, bg="#252526")
        date_frame.pack(fill=tk.X, padx=10, pady=10)

        tk.Label(date_frame, text="Date Range:", fg="white",
                 bg="#252526").pack(side=tk.LEFT, padx=5)

        tk.Label(date_frame, text="From:", fg="white",
                 bg="#252526").pack(side=tk.LEFT, padx=5)
        self.date_from_var = tk.StringVar(
            value=datetime.now().strftime("%Y-%m-%d"))
        date_from = DateEntry(date_frame, textvariable=self.date_from_var,
                              background='#00acc1', foreground='white', borderwidth=2,
                              font=("Segoe UI", 10))
        date_from.pack(side=tk.LEFT, padx=5)
        date_from.bind("<<DateEntrySelected>>", lambda e: self.perform_search())

        tk.Label(date_frame, text="To:", fg="white",
                 bg="#252526").pack(side=tk.LEFT, padx=5)
        self.date_to_var = tk.StringVar(
            value=(datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d"))
        date_to = DateEntry(date_frame, textvariable=self.date_to_var,
                            background='#00acc1', foreground='white', borderwidth=2,
                            font=("Segoe UI", 10))
        date_to.pack(side=tk.LEFT, padx=5)
        date_to.bind("<<DateEntrySelected>>", lambda e: self.perform_search())

        ttk.Button(date_frame, text="Reset Dates",
                   command=self.reset_dates).pack(side=tk.LEFT, padx=5)

        # Results Frame
        results_frame = tk.LabelFrame(self, text="📋 Search Results", fg="#00acc1", bg="#252526",
                                      font=("Segoe UI", 11, "bold"), relief=tk.FLAT, borderwidth=2)
        results_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # Scrollbar and Treeview
        scrollbar = ttk.Scrollbar(results_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.tree = ttk.Treeview(
            results_frame, height=15,
            columns=("Date", "Time", "League", "Sport",
                     "Match", "Venue", "Status"),
            show="headings",
            yscrollcommand=scrollbar.set)

        scrollbar.config(command=self.tree.yview)

        self.tree.column("Date", width=100, anchor="center")
        self.tree.column("Time", width=80, anchor="center")
        self.tree.column("League", width=120, anchor="w")
        self.tree.column("Sport", width=100, anchor="w")
        self.tree.column("Match", width=200, anchor="w")
        self.tree.column("Venue", width=120, anchor="w")
        self.tree.column("Status", width=100, anchor="center")

        for col in ("Date", "Time", "League", "Sport", "Match", "Venue", "Status"):
            self.tree.heading(col, text=col)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Configure row colors based on status
        self.tree.tag_configure("scheduled", foreground="white")
        self.tree.tag_configure("in_progress", foreground="#FFD700")
        self.tree.tag_configure("completed", foreground="#00DD00")
        self.tree.tag_configure("postponed", foreground="#FFA500")
        self.tree.tag_configure("cancelled", foreground="#FF6347")

        # Result count label
        count_frame = tk.Frame(self, bg="#1e1e1e")
        count_frame.pack(fill=tk.X, padx=20, pady=5)

        self.result_count_label = tk.Label(
            count_frame, text="Results: 0", fg="#00acc1", bg="#1e1e1e",
            font=("Segoe UI", 10))
        self.result_count_label.pack(anchor="w")

    def perform_search(self):
        """Perform search with all applied filters."""
        # Clear existing results
        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            # Get all events
            events = self.data_manager.fetch_events()
            search_term = self.search_var.get().lower()

            # Parse dates
            try:
                date_from = datetime.strptime(
                    self.date_from_var.get(), "%Y-%m-%d").date()
                date_to = datetime.strptime(
                    self.date_to_var.get(), "%Y-%m-%d").date()
            except:
                date_from = datetime.now().date()
                date_to = datetime.now().date() + timedelta(days=30)

            # Apply filters
            filtered_events = []
            for e in events:
                # Parse event date
                if isinstance(e['event_date'], str):
                    try:
                        event_date = datetime.strptime(
                            e['event_date'], "%Y-%m-%d").date()
                    except:
                        continue
                else:
                    event_date = e['event_date']

                # Apply date range filter
                if not (date_from <= event_date <= date_to):
                    continue

                # Apply league filter
                if self.league_var.get() != "All Leagues":
                    if e.get('league_name') != self.league_var.get():
                        continue

                # Apply sport filter
                if self.sport_var.get() != "All Sports":
                    if e.get('sport_name') != self.sport_var.get():
                        continue

                # Apply status filter
                if self.status_var.get() != "All Statuses":
                    if e['status'] != self.status_var.get():
                        continue

                # Apply venue filter
                if self.venue_var.get() != "All Venues":
                    if e.get('venue') != self.venue_var.get():
                        continue

                # Apply global search term
                if search_term:
                    match_text = (
                        f"{e.get('home_team_name', '')} {e.get('away_team_name', '')} "
                        f"{e.get('league_name', '')} {e.get('sport_name', '')} "
                        f"{e.get('venue', '')}".lower()
                    )
                    if search_term not in match_text:
                        continue

                filtered_events.append(e)

            # Sort by date and time
            def normalize_date(value):
                if isinstance(value, str):
                    try:
                        return datetime.strptime(value, "%Y-%m-%d").date()
                    except ValueError:
                        return datetime.now().date()
                if isinstance(value, datetime):
                    return value.date()
                if isinstance(value, date):
                    return value
                if hasattr(value, 'date'):
                    return value.date()
                return datetime.now().date()

            def normalize_time(value):
                if value is None:
                    return None
                if isinstance(value, str):
                    try:
                        return datetime.strptime(value, "%H:%M").time()
                    except ValueError:
                        return None
                if isinstance(value, timedelta):
                    total_seconds = int(value.total_seconds())
                    hours = (total_seconds // 3600) % 24
                    minutes = (total_seconds % 3600) // 60
                    seconds = total_seconds % 60
                    return time(hour=hours, minute=minutes, second=seconds)
                if isinstance(value, datetime):
                    return value.time()
                if isinstance(value, time):
                    return value
                if hasattr(value, 'hour') and hasattr(value, 'minute'):
                    seconds = getattr(value, 'second', 0)
                    return time(hour=value.hour, minute=value.minute, second=seconds)
                if hasattr(value, 'strftime'):
                    try:
                        return datetime.strptime(value.strftime("%H:%M"), "%H:%M").time()
                    except ValueError:
                        return None
                return None

            def format_time(value):
                if isinstance(value, str) and value:
                    return value
                normalized = normalize_time(value)
                if normalized is None:
                    return "--:--"
                return normalized.strftime("%H:%M")

            def sort_key(event):
                date_obj = normalize_date(event['event_date'])
                time_obj = normalize_time(event.get('start_time'))
                return (date_obj, time_obj or datetime.min.time())

            filtered_events.sort(key=sort_key)

            # Add to tree
            for event in filtered_events:
                # Format date
                event_date = event['event_date']
                if isinstance(event_date, str):
                    date_str = event_date
                else:
                    date_obj = normalize_date(event_date)
                    date_str = date_obj.strftime("%Y-%m-%d")

                time_str = format_time(event.get('start_time'))

                match_text = f"{event['home_team_name']} vs {event['away_team_name']}"

                self.tree.insert("", "end", values=(
                    date_str,
                    time_str,
                    event.get('league_name', '-'),
                    event.get('sport_name', '-'),
                    match_text,
                    event.get('venue', '-'),
                    event['status'].title()
                ), tags=(event['status'],))

            # Update result count
            self.result_count_label.config(
                text=f"Results: {len(filtered_events)} event(s)")

        except Exception as e:
            messagebox.showerror(
                "Search Error", f"Error performing search: {str(e)}")

    def clear_search(self):
        """Clear all search terms and filters."""
        self.search_var.set("")
        self.league_var.set("All Leagues")
        self.sport_var.set("All Sports")
        self.status_var.set("All Statuses")
        self.venue_var.set("All Venues")
        self.reset_dates()
        self.perform_search()

    def reset_dates(self):
        """Reset dates to default range."""
        self.date_from_var.set(datetime.now().strftime("%Y-%m-%d"))
        self.date_to_var.set(
            (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d"))
        self.perform_search()

    def refresh_search(self):
        """Refresh the search results."""
        self.perform_search()
