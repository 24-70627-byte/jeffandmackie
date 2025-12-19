import tkinter as tk
from tkinter import ttk
from database.interfaces import IDataManager
from datetime import datetime, timedelta


class Dashboard(tk.Frame):
    """Main dashboard view - shows overview of system status and upcoming events."""

    def __init__(self, parent, data_manager: IDataManager, current_user: dict):
        super().__init__(parent)
        self.data_manager = data_manager
        self.current_user = current_user

        self.configure(bg="#1e1e1e")
        self._build_ui()

    def _build_ui(self):
        # Header
        header = tk.Label(
            self, text="📊 Dashboard", fg="#00acc1", bg="#1e1e1e",
            font=("Segoe UI", 24, "bold"))
        header.pack(pady=20)

        # Welcome message with current date/time
        current_datetime = datetime.now().strftime("%A, %B %d, %Y - %I:%M %p")
        welcome = tk.Label(
            self, text=f"Welcome, {self.current_user.get('full_name') or self.current_user['username']}! 👋",
            fg="white", bg="#1e1e1e", font=("Segoe UI", 14, "bold"))
        welcome.pack(pady=5)

        date_label = tk.Label(
            self, text=current_datetime, fg="#888888", bg="#1e1e1e",
            font=("Segoe UI", 10))
        date_label.pack(pady=(0, 10))

        # Stats grid
        stats_frame = tk.Frame(self, bg="#1e1e1e")
        stats_frame.pack(fill=tk.X, padx=20, pady=20)

        # Get stats
        leagues = self.data_manager.fetch_leagues()
        events = self.data_manager.fetch_events()

        # Calculate different time ranges
        today = datetime.now().date()
        tomorrow = today + timedelta(days=1)
        next_week = today + timedelta(days=7)
        next_month = today + timedelta(days=30)
        next_year = today + timedelta(days=365)

        # Count events in different time ranges
        events_today = [e for e in events if e['event_date'] == today]
        events_this_week = [e for e in events if today <=
                            e['event_date'] <= next_week]
        events_this_month = [e for e in events if today <=
                             e['event_date'] <= next_month]
        events_this_year = [e for e in events if today <=
                            e['event_date'] <= next_year]
        scheduled = [e for e in events if e['status'] == 'scheduled']
        in_progress = [e for e in events if e['status'] == 'in_progress']
        completed = [e for e in events if e['status'] == 'completed']

        # First row of stats
        self._create_stat_card(
            stats_frame, f"{len(leagues)}", "Active Leagues", "📋")
        self._create_stat_card(
            stats_frame, f"{len(events)}", "Total Events", "📅")
        self._create_stat_card(
            stats_frame, f"{len(events_today)}", "Events Today", "🎯")
        self._create_stat_card(
            stats_frame, f"{len(scheduled)}", "Scheduled", "🗓️")

        # Second row of stats
        stats_frame2 = tk.Frame(self, bg="#1e1e1e")
        stats_frame2.pack(fill=tk.X, padx=20, pady=(0, 20))

        self._create_stat_card(
            stats_frame2, f"{len(events_this_week)}", "Next 7 Days", "⏰")
        self._create_stat_card(
            stats_frame2, f"{len(events_this_month)}", "Next 30 Days", "📆")
        self._create_stat_card(
            stats_frame2, f"{len(in_progress)}", "In Progress", "▶️")
        self._create_stat_card(
            stats_frame2, f"{len(completed)}", "Completed", "✅")

        # Separator
        ttk.Separator(self, orient='horizontal').pack(fill=tk.X, pady=10)

        # Month selector frame
        selector_frame = tk.Frame(self, bg="#1e1e1e")
        selector_frame.pack(fill=tk.X, padx=20, pady=10)

        tk.Label(selector_frame, text="📅 Filter by Month:",
                 fg="#00acc1", bg="#1e1e1e",
                 font=("Segoe UI", 14, "bold")).pack(side=tk.LEFT, padx=(0, 15))

        # Month dropdown
        self.month_var = tk.StringVar(value=datetime.now().strftime("%B %Y"))

        # Generate month options (current month + next 11 months)
        months = []
        current = datetime.now()
        for i in range(12):
            month_date = current + timedelta(days=30*i)
            months.append(month_date.strftime("%B %Y"))

        month_combo = ttk.Combobox(
            selector_frame,
            textvariable=self.month_var,
            values=months,
            state="readonly",
            width=20,
            font=("Segoe UI", 10)
        )
        month_combo.pack(side=tk.LEFT, padx=5)
        month_combo.bind("<<ComboboxSelected>>", lambda e: self.update_events_table())

        # Refresh button
        ttk.Button(selector_frame, text="🔄 Refresh",
                   command=self.refresh_dashboard).pack(side=tk.RIGHT, padx=5)

        # Events table frame
        table_frame = tk.Frame(self, bg="#1e1e1e")
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # Add scrollbar
        scrollbar = ttk.Scrollbar(table_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Treeview for upcoming events
        self.tree = ttk.Treeview(
            table_frame, height=10,
            columns=("Date", "Time", "League", "Match", "Venue", "Status"),
            show="headings",
            yscrollcommand=scrollbar.set)

        scrollbar.config(command=self.tree.yview)

        self.tree.column("Date", width=100, anchor="center")
        self.tree.column("Time", width=80, anchor="center")
        self.tree.column("League", width=120)
        self.tree.column("Match", width=250)
        self.tree.column("Venue", width=150)
        self.tree.column("Status", width=100, anchor="center")

        for col in ("Date", "Time", "League", "Match", "Venue", "Status"):
            self.tree.heading(col, text=col)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Configure row colors based on status
        self.tree.tag_configure("scheduled", foreground="white")
        self.tree.tag_configure("in_progress", foreground="#FFD700")
        self.tree.tag_configure("completed", foreground="#00DD00")
        self.tree.tag_configure("postponed", foreground="#FFA500")
        self.tree.tag_configure("cancelled", foreground="#FF6347")

        # Stats summary at bottom
        ttk.Separator(self, orient='horizontal').pack(fill=tk.X, pady=10)

        summary_frame = tk.Frame(self, bg="#252526")
        summary_frame.pack(fill=tk.X, padx=20, pady=10)

        # Calculate additional stats
        active_leagues = [l for l in leagues if l['status'] == 'active']
        sports = self.data_manager.fetch_sports()
        admins = self.data_manager.get_all_admins()

        summary_text = f"""
        System Status: ✅ Online  |  Database: ✅ Connected
        Active Leagues: {len(active_leagues)} of {len(leagues)}  |  Sports: {len(sports)}  |  Administrators: {len(admins)}
        Current User: {self.current_user['username']} ({self.current_user.get('full_name', 'N/A')})
        Last Login: {self.current_user.get('last_login', 'N/A')}
        """

        summary_label = tk.Label(
            summary_frame, text=summary_text, fg="white", bg="#252526",
            font=("Segoe UI", 9), justify=tk.LEFT)
        summary_label.pack(anchor="w", padx=10, pady=10)

        # Initial load of events
        self.update_events_table()

    def update_events_table(self):
        """Update the events table based on selected month."""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Get all events
        events = self.data_manager.fetch_events()

        # Parse selected month
        selected_month = self.month_var.get()
        try:
            selected_date = datetime.strptime(selected_month, "%B %Y")
            # Get first and last day of selected month
            start_date = selected_date.replace(day=1).date()
            # Get last day of month
            if selected_date.month == 12:
                end_date = selected_date.replace(year=selected_date.year + 1, month=1, day=1).date() - timedelta(days=1)
            else:
                end_date = selected_date.replace(month=selected_date.month + 1, day=1).date() - timedelta(days=1)

            range_label = selected_month
        except:
            # Fallback to current month
            # amazonq-ignore-next-line
            # amazonq-ignore-next-line
            today = datetime.now().date()
            start_date = today.replace(day=1)
            end_date = today + timedelta(days=30)
            range_label = datetime.now().strftime("%B %Y")

        # Normalize dates and filter events
        # Important: Include events from today onwards (today <= event_date <= end_date)
        filtered_events = []
        today = datetime.now().date()

        for e in events:
            # Convert event_date to date object if it's a string
            if isinstance(e['event_date'], str):
                try:
                    event_date = datetime.strptime(
                        e['event_date'], "%Y-%m-%d").date()
                except:
                    continue
            elif hasattr(e['event_date'], 'date'):
                event_date = e['event_date'].date() if callable(e['event_date'].date) else e['event_date']
            else:
                event_date = e['event_date']

            # Check if event is within selected month
            if start_date <= event_date <= end_date:
                e['event_date_obj'] = event_date
                filtered_events.append(e)

        # Sort by date and time
        def sort_key(event):
            date_obj = event.get('event_date_obj', event['event_date'])

            # Parse time for sorting
            start_time = event.get('start_time')
            if isinstance(start_time, str):
                try:
                    time_obj = datetime.strptime(start_time, "%H:%M").time()
                except:
                    time_obj = datetime.min.time()
            elif hasattr(start_time, 'time'):
                time_obj = start_time.time() if hasattr(start_time, 'time') else start_time
            else:
                time_obj = datetime.min.time()

            return (date_obj, time_obj)

        filtered_events.sort(key=sort_key)

        # Update label with count
        count_label = f"📅 {range_label} ({len(filtered_events)} events)"

        # Add events to table
        for event in filtered_events:
            match_text = f"{event['home_team_name']} vs {event['away_team_name']}"

            # Format time
            if isinstance(event['start_time'], str):
                time_str = event['start_time']
            elif hasattr(event['start_time'], 'strftime'):
                time_str = event['start_time'].strftime("%H:%M")
            else:
                time_str = str(event['start_time'])

            # Use the normalized date object
            event_date_obj = event.get('event_date_obj', event['event_date'])
            if isinstance(event_date_obj, str):
                date_str = event_date_obj
            elif hasattr(event_date_obj, 'strftime'):
                date_str = event_date_obj.strftime("%Y-%m-%d")
            else:
                date_str = str(event_date_obj)

            # Calculate days until event
            try:
                if isinstance(event_date_obj, str):
                    event_date_only = datetime.strptime(
                        event_date_obj, "%Y-%m-%d").date()
                else:
                    event_date_only = event_date_obj

                days_until = (event_date_only - today).days

                if days_until == 0:
                    date_display = f"{date_str} (Today)"
                elif days_until == 1:
                    date_display = f"{date_str} (Tomorrow)"
                elif days_until <= 7:
                    date_display = f"{date_str} ({days_until}d)"
                else:
                    date_display = date_str
            except Exception as e:
                date_display = date_str

            # Insert with status tag for coloring
            status_tag = event['status']
            self.tree.insert("", "end", values=(
                date_display,
                time_str,
                event['league_name'],
                match_text,
                event['venue'] or "-",
                event['status'].title()
            ), tags=(status_tag,))

        # Show message if no events
        if not filtered_events:
            self.tree.insert("", "end", values=(
                "-", "-", "-",
                f"No events scheduled for {range_label.lower()}",
                "-", "-"
            ))

        # Show active leagues without events
        active_leagues = [l for l in self.data_manager.fetch_leagues() if l['status'] == 'active']
        leagues_with_events = set([e['league_name'] for e in events])
        leagues_without_events = [l['name'] for l in active_leagues if l['name'] not in leagues_with_events]

        if leagues_without_events:
            self.tree.insert("", "end", values=(
                "-", "-", "-",
                f"ℹ️ Active leagues with no events: {', '.join(leagues_without_events)}",
                "-", "-"
            ), tags=("info",))
            self.tree.tag_configure("info", foreground="#FFD700")

    def refresh_dashboard(self):
        """Refresh all dashboard data."""
        # Rebuild the entire UI to get fresh data
        for widget in self.winfo_children():
            widget.destroy()
        self._build_ui()

    def _create_stat_card(self, parent, value: str, label: str, icon: str):
        """Create a statistic card with hover effect."""
        card = tk.Frame(parent, bg="#252526", relief=tk.RAISED, bd=1)
        card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10)

        # Icon
        tk.Label(card, text=icon, fg="#00acc1", bg="#252526",
                 font=("Segoe UI", 24)).pack(pady=(15, 5))

        # Value
        tk.Label(card, text=value, fg="#00acc1", bg="#252526",
                 font=("Segoe UI", 28, "bold")).pack()

        # Label
        tk.Label(card, text=label, fg="white", bg="#252526",
                 font=("Segoe UI", 10)).pack(pady=(5, 15))

        # Add hover effect
        def on_enter(e):
            card.configure(relief=tk.SUNKEN, bg="#2a2a2a")
            for child in card.winfo_children():
                if isinstance(child, tk.Label):
                    child.configure(bg="#2a2a2a")

        def on_leave(e):
            card.configure(relief=tk.RAISED, bg="#252526")
            for child in card.winfo_children():
                if isinstance(child, tk.Label):
                    child.configure(bg="#252526")

        card.bind("<Enter>", on_enter)
        card.bind("<Leave>", on_leave)
