"""Analytics view showing quick stats cards and basic summaries for students to explore."""

import tkinter as tk
from tkinter import ttk, messagebox
from database.interfaces import IDataManager
from datetime import datetime, timedelta


class Analytics(tk.Frame):
    """Analytics and reporting module - simple card-based statistics."""

    def __init__(self, parent, data_manager: IDataManager, current_user: dict):
        super().__init__(parent)
        self.data_manager = data_manager
        self.current_user = current_user
        self.configure(bg="#0a0e27")

        self._build_ui()
        self.load_analytics()

    def _build_ui(self):
        """Build analytics interface."""
        # Header
        header = tk.Label(
            self, text="📊 Analytics & Reports", fg="#6366f1", bg="#0a0e27",
            font=("Segoe UI", 24, "bold"))
        header.pack(pady=20)

        # Refresh button
        refresh_frame = tk.Frame(self, bg="#0a0e27")
        refresh_frame.pack(fill=tk.X, padx=20, pady=10)

        ttk.Button(refresh_frame, text="🔄 Refresh Data",
                   command=self.load_analytics).pack(side=tk.RIGHT)

        # Scrollable content
        canvas = tk.Canvas(self, bg="#0a0e27", highlightthickness=0)
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        self.content_frame = tk.Frame(canvas, bg="#0a0e27")

        self.content_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=self.content_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=20)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def load_analytics(self):
        """Load and display analytics."""
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        try:
            self._show_overview()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load analytics: {str(e)}")

    def _create_stat_card(self, parent, title, value, subtitle="", icon="📊", color="#6366f1"):
        """Create a modern stat card."""
        card = tk.Frame(parent, bg="#252b48", relief="flat", bd=0, width=200, height=200)
        card.pack(side=tk.LEFT, fill=tk.NONE, expand=False, padx=10, pady=5)
        card.pack_propagate(False)

        # Content container
        content = tk.Frame(card, bg="#252b48")
        content.place(relx=0.5, rely=0.5, anchor="center")

        # Icon
        tk.Label(content, text=icon, bg="#252b48", fg=color,
                 font=("Segoe UI", 36)).pack(pady=(0, 10))

        # Value
        tk.Label(content, text=str(value), bg="#252b48", fg="#f8fafc",
                 font=("Segoe UI", 38, "bold")).pack()

        # Title
        tk.Label(content, text=title, bg="#252b48", fg="#94a3b8",
                 font=("Segoe UI", 11)).pack(pady=(5, 0))

        # Subtitle
        if subtitle:
            tk.Label(content, text=subtitle, bg="#252b48", fg=color,
                     font=("Segoe UI", 10, "bold")).pack(pady=(3, 0))

    def _show_overview(self):
        """Show overview dashboard with key metrics."""
        events = self.data_manager.fetch_events()
        leagues = self.data_manager.fetch_leagues()
        sports = self.data_manager.fetch_sports()
        teams = self.data_manager.fetch_teams()

        today = datetime.now().date()

        # Calculate stats
        scheduled = len([e for e in events if e['status'] == 'scheduled'])
        completed = len([e for e in events if e['status'] == 'completed'])
        in_progress = len([e for e in events if e['status'] == 'in_progress'])
        cancelled = len([e for e in events if e['status'] == 'cancelled'])
        active_leagues = len([l for l in leagues if l['status'] == 'active'])

        # Section: Overview Stats
        tk.Label(self.content_frame, text="Overview Statistics", bg="#0a0e27",
                 fg="#f8fafc", font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=20, pady=(10, 20))

        row1 = tk.Frame(self.content_frame, bg="#0a0e27")
        row1.pack(fill=tk.X, padx=10)

        self._create_stat_card(row1, "Total Events", len(events), "", "📅", "#6366f1")
        self._create_stat_card(row1, "Active Leagues", active_leagues, "", "🏆", "#8b5cf6")
        self._create_stat_card(row1, "Sports", len(sports), "", "⚽", "#10b981")
        self._create_stat_card(row1, "Teams", len(teams), "", "👥", "#f59e0b")

        # Section: Event Status
        tk.Label(self.content_frame, text="Event Status", bg="#0a0e27",
                 fg="#f8fafc", font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=20, pady=(30, 20))

        row2 = tk.Frame(self.content_frame, bg="#0a0e27")
        row2.pack(fill=tk.X, padx=10)

        self._create_stat_card(row2, "Scheduled", scheduled, f"{scheduled/max(len(events),1)*100:.0f}%", "🗓️", "#6366f1")
        self._create_stat_card(row2, "In Progress", in_progress, f"{in_progress/max(len(events),1)*100:.0f}%", "▶️", "#f59e0b")
        self._create_stat_card(row2, "Completed", completed, f"{completed/max(len(events),1)*100:.0f}%", "✅", "#10b981")
        self._create_stat_card(row2, "Cancelled", cancelled, f"{cancelled/max(len(events),1)*100:.0f}%", "❌", "#ef4444")

        # Section: League Breakdown
        tk.Label(self.content_frame, text="Top Leagues", bg="#0a0e27",
                 fg="#f8fafc", font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=20, pady=(40, 15))

        league_card = tk.Frame(self.content_frame, bg="#252b48", relief="flat")
        league_card.pack(fill=tk.X, padx=20, pady=(0, 10))

        league_stats = {}
        for e in events:
            league = e.get('league_name', 'Unknown')
            league_stats[league] = league_stats.get(league, 0) + 1

        sorted_leagues = sorted(league_stats.items(), key=lambda x: x[1], reverse=True)[:5]

        if sorted_leagues:
            for i, (league, count) in enumerate(sorted_leagues):
                row = tk.Frame(league_card, bg="#252b48")
                row.pack(fill=tk.X, padx=25, pady=12)

                # Rank badge
                rank_label = tk.Label(row, text=f"#{i+1}", bg="#6366f1", fg="white",
                                     font=("Segoe UI", 10, "bold"), width=4)
                rank_label.pack(side=tk.LEFT, padx=(0, 15))

                # League name
                tk.Label(row, text=league, bg="#252b48", fg="#f8fafc",
                         font=("Segoe UI", 11), anchor="w").pack(side=tk.LEFT, fill=tk.X, expand=True)

                # Event count
                tk.Label(row, text=f"{count} events", bg="#252b48", fg="#10b981",
                         font=("Segoe UI", 10, "bold")).pack(side=tk.RIGHT)
        else:
            tk.Label(league_card, text="No league data available", bg="#252b48", fg="#94a3b8",
                     font=("Segoe UI", 11)).pack(pady=20)

        # Section: Recent Activity
        tk.Label(self.content_frame, text="Recent Events", bg="#0a0e27",
                 fg="#f8fafc", font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=20, pady=(40, 15))

        activity_card = tk.Frame(self.content_frame, bg="#252b48", relief="flat")
        activity_card.pack(fill=tk.X, padx=20, pady=(0, 20))

        recent_events = sorted(events, key=lambda x: x.get('created_at', ''), reverse=True)[:5]

        if recent_events:
            for event in recent_events:
                row = tk.Frame(activity_card, bg="#1a1f3a", relief="flat")
                row.pack(fill=tk.X, padx=15, pady=8)

                status_colors = {
                    'scheduled': '#6366f1',
                    'in_progress': '#f59e0b',
                    'completed': '#10b981',
                    'cancelled': '#ef4444'
                }

                match_frame = tk.Frame(row, bg="#1a1f3a")
                match_frame.pack(fill=tk.X, padx=15, pady=10)

                tk.Label(match_frame, text=f"{event['home_team_name']} vs {event['away_team_name']}",
                         bg="#1a1f3a", fg="#f8fafc", font=("Segoe UI", 11, "bold"), anchor="w").pack(side=tk.LEFT, fill=tk.X, expand=True)

                status_frame = tk.Frame(match_frame, bg=status_colors.get(event['status'], '#94a3b8'), relief="flat")
                status_frame.pack(side=tk.RIGHT, padx=(10, 0))
                tk.Label(status_frame, text=event['status'].upper(), bg=status_colors.get(event['status'], '#94a3b8'),
                         fg="white", font=("Segoe UI", 8, "bold"), padx=8, pady=2).pack()

                tk.Label(match_frame, text=str(event['event_date']), bg="#1a1f3a", fg="#94a3b8",
                         font=("Segoe UI", 9)).pack(side=tk.RIGHT, padx=(0, 10))
        else:
            tk.Label(activity_card, text="No recent events", bg="#252b48", fg="#94a3b8",
                     font=("Segoe UI", 11)).pack(pady=20)
