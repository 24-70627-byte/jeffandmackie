"""Main Tkinter shell for switching between dashboard, scheduler, and bracket views."""

import tkinter as tk
from tkinter import ttk, messagebox
from database.interfaces import IDataManager
from config.settings import APP_CONFIG


class MainApplication(tk.Tk):
    """
    Midnight Teal Themed Sidebar Application
    Supports dynamic view switching.
    """

    def __init__(self, data_manager: IDataManager):
        super().__init__()
        self.data_manager = data_manager
        self.current_user = None
        self.current_view = None

        self._setup_window()
        self._setup_styles()
        self._build_layout()
        self._build_sidebar()

    # -------------------------
    # WINDOW & THEME
    # -------------------------
    def _setup_window(self):
        """Configure base window size, title, theme color, and icon."""
        self.title(APP_CONFIG.get("title", "Sports Management Dashboard"))
        self.geometry(APP_CONFIG.get("geometry", "1400x800"))
        self.minsize(APP_CONFIG.get("min_width", 1200), APP_CONFIG.get("min_height", 700))
        self.configure(bg="#0a0e27")

        # Try to set window icon if available
        try:
            self.iconbitmap("icon.ico")
        except:
            pass

    def _setup_styles(self):
        """Apply a modern dark theme for frames, labels, buttons, and tables."""
        style = ttk.Style()
        style.theme_use("clam")

        # Modern color scheme
        bg_primary = "#0a0e27"
        bg_card = "#252b48"
        accent = "#6366f1"
        text = "#f8fafc"

        # Frame styles
        style.configure("TFrame", background=bg_primary)
        style.configure("Card.TFrame", background=bg_card, relief="flat")

        # Label styles
        style.configure("TLabel", background=bg_primary, foreground=text, font=("Segoe UI", 10))
        style.configure("Header.TLabel", font=("Segoe UI", 24, "bold"), foreground=accent)
        style.configure("Title.TLabel", font=("Segoe UI", 16, "bold"), foreground=text)

        # Button styles - Modern gradient effect
        style.configure("TButton",
                       background=accent,
                       foreground="white",
                       borderwidth=0,
                       focuscolor="none",
                       font=("Segoe UI", 10, "bold"),
                       padding=(20, 10))
        style.map("TButton",
                 background=[("active", "#818cf8"), ("pressed", "#4f46e5")],
                 relief=[("pressed", "flat"), ("active", "flat")])

        # Treeview styles - Modern table design
        style.configure("Treeview",
                       background=bg_card,
                       fieldbackground=bg_card,
                       foreground=text,
                       borderwidth=0,
                       rowheight=35,
                       font=("Segoe UI", 10))
        style.configure("Treeview.Heading",
                       background="#1a1f3a",
                       foreground=accent,
                       borderwidth=0,
                       relief="flat",
                       font=("Segoe UI", 11, "bold"))
        style.map("Treeview",
                 background=[("selected", accent)],
                 foreground=[("selected", "white")])
        style.map("Treeview.Heading",
                 background=[("active", "#252b48")])

    # -------------------------
    # LAYOUT
    # -------------------------
    def _build_layout(self):
        """Create sidebar and main content containers."""
        # Modern sidebar with gradient effect
        self.sidebar = tk.Frame(self, bg="#1a1f3a", width=280)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)
        self.sidebar.pack_propagate(False)

        # Add subtle border
        border = tk.Frame(self, bg="#334155", width=1)
        border.pack(side=tk.LEFT, fill=tk.Y)

        self.content_area = tk.Frame(self, bg="#0a0e27")
        self.content_area.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

    def _build_sidebar(self):
        """Render navigation buttons and user card in the sidebar."""
        # Modern header with gradient background
        header_frame = tk.Frame(self.sidebar, bg="#252b48", height=100)
        header_frame.pack(fill=tk.X, pady=(0, 30))
        header_frame.pack_propagate(False)

        tk.Label(
            header_frame,
            text="⚡",
            bg="#252b48",
            fg="#6366f1",
            font=("Segoe UI", 32)
        ).pack(pady=(20, 5))

        tk.Label(
            header_frame,
            text="SCHEDULER",
            bg="#252b48",
            fg="#f8fafc",
            font=("Segoe UI", 14, "bold")
        ).pack()

        # Navigation buttons with modern design
        self._add_nav_button("📊  Dashboard", "dashboard", "📊")
        self._add_nav_button("📅  Schedule", "scheduler", "📅")
        self._add_nav_button("🔍  Search", "search", "🔍")
        self._add_nav_button("📈  Analytics", "analytics", "📈")
        self._add_nav_button("🏆  Tournament", "tournament", "🏆")
        self._add_nav_button("⚙️  Data Management", "data_management", "⚙️")
        self._add_nav_button("👥  Admins", "admins", "👥")

        # Spacer
        tk.Frame(self.sidebar, bg="#1a1f3a", height=20).pack(fill=tk.BOTH, expand=True)

        # User card at bottom
        if self.current_user:
            user_card = tk.Frame(self.sidebar, bg="#252b48")
            user_card.pack(fill=tk.X, padx=15, pady=15)

            tk.Label(
                user_card,
                text="👤",
                bg="#252b48",
                fg="#6366f1",
                font=("Segoe UI", 20)
            ).pack(pady=(10, 5))

            tk.Label(
                user_card,
                text=self.current_user.get('username', 'Admin'),
                bg="#252b48",
                fg="#f8fafc",
                font=("Segoe UI", 11, "bold")
            ).pack()

            tk.Label(
                user_card,
                text=self.current_user.get('full_name', ''),
                bg="#252b48",
                fg="#94a3b8",
                font=("Segoe UI", 9)
            ).pack(pady=(0, 10))

        # Modern logout button
        logout_btn = tk.Button(
            self.sidebar,
            text="🚪  Logout",
            command=self.logout,
            bg="#ef4444",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            bd=0,
            padx=20,
            pady=12,
            cursor="hand2",
            activebackground="#dc2626",
            activeforeground="white"
        )
        logout_btn.pack(fill=tk.X, padx=15, pady=(0, 15))

    def logout(self):
        """Logout and close application."""
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.destroy()

    def _add_nav_button(self, text: str, target: str, icon: str):
        """Create a styled sidebar button that loads the requested view."""
        btn_frame = tk.Frame(self.sidebar, bg="#1a1f3a")
        btn_frame.pack(fill=tk.X, padx=15, pady=5)

        btn = tk.Button(
            btn_frame,
            text=text,
            bg="#252b48",
            fg="#f8fafc",
            bd=0,
            font=("Segoe UI", 11),
            anchor="w",
            padx=20,
            pady=15,
            activebackground="#6366f1",
            activeforeground="white",
            cursor="hand2",
            relief="flat",
            command=lambda: self.show_view(target)
        )
        btn.pack(fill=tk.X)

        # Hover effects
        def on_enter(e):
            btn.configure(bg="#6366f1", fg="white")

        def on_leave(e):
            btn.configure(bg="#252b48", fg="#f8fafc")

        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)

    # -------------------------
    # VIEW SWITCHING
    # -------------------------
    def show_view(self, view_name: str):
        """Swap the main content to the selected view module safely."""
        for widget in self.content_area.winfo_children():
            widget.destroy()

        try:
            if view_name == "dashboard":
                from ui.dashboard import Dashboard
                view = Dashboard(self.content_area,
                                 self.data_manager, self.current_user)

            elif view_name == "scheduler":
                from ui.event_scheduler import EventScheduler
                view = EventScheduler(
                    self.content_area, self.data_manager, self.current_user)

            elif view_name == "search":
                from ui.search_filter import SearchAndFilter
                view = SearchAndFilter(
                    self.content_area, self.data_manager, self.current_user)

            elif view_name == "analytics":
                from ui.analytics import Analytics
                view = Analytics(
                    self.content_area, self.data_manager, self.current_user)

            elif view_name == "data_management":
                from ui.data_management import DataManagement
                view = DataManagement(
                    self.content_area, self.data_manager, self.current_user)

            elif view_name == "tournament":
                from ui.tournament_scheduler_db import TournamentScheduler
                view = TournamentScheduler(
                    self.content_area, self.data_manager, self.current_user)

            elif view_name == "admins":
                from ui.admin_management import AdminManagement
                view = AdminManagement(
                    self.content_area, self.data_manager, self.current_user)

            else:
                raise Exception(f"Unknown view: {view_name}")

            view.pack(fill=tk.BOTH, expand=True, padx=30, pady=30)
            self.current_view = view

        except Exception as e:
            messagebox.showerror(
                "View Load Error", f"Failed to load view '{view_name}':\n\n{str(e)}")

    # -------------------------
    # RUN METHOD
    # -------------------------
    def run(self):
        """Start the Tkinter event loop with graceful close handling."""
        try:
            self.protocol("WM_DELETE_WINDOW", self.on_closing)
            self.mainloop()
        except Exception as e:
            messagebox.showerror("Application Error", str(e))

    def on_closing(self):
        """Handle window close event."""
        if messagebox.askyesno("Exit", "Are you sure you want to exit?"):
            self.destroy()
