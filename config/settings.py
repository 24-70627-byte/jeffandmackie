
# Database Configuration
DATABASE_CONFIG = {
    # amazonq-ignore-next-line
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "",
    "database": "sports_db"
}

# Application Configuration
APP_CONFIG = {
    "title": "Sports Management Dashboard",
    "geometry": "1400x800",
    "resizable": True,
    "min_width": 1200,
    "min_height": 700
}

# UI Theme Configuration - Modern 2025 Design
THEME_CONFIG = {
    "bg_primary": "#0a0e27",        # Deep navy blue
    "bg_secondary": "#1a1f3a",      # Lighter navy
    "bg_card": "#252b48",           # Card background
    "accent": "#6366f1",            # Modern indigo
    "accent_hover": "#818cf8",      # Lighter indigo
    "success": "#10b981",           # Green
    "warning": "#f59e0b",           # Amber
    "danger": "#ef4444",            # Red
    "text_primary": "#f8fafc",      # Almost white
    "text_secondary": "#94a3b8",    # Slate gray
    "border": "#334155",            # Border color
    "gradient_start": "#6366f1",    # Gradient start
    "gradient_end": "#8b5cf6",      # Gradient end (purple)
}


LEAGUE_OPTIONS = [
    # --- Soccer ---
    "Premier League",
    "La Liga",
    "Serie A",
    "Bundesliga",
    "Champions League",
    "Europa League",

    # --- Basketball ---
    "NBA",
    "EuroLeague",
    "College Basketball",
    "WNBA",

    # --- Formula 1 ---
    "F1 World Championship",
    "Monaco Grand Prix",
    "British Grand Prix",
    "Italian Grand Prix",

    # --- Billiards/Snooker ---
    "World Pool Championship",
    "Mosconi Cup",
    "World Snooker Championship",
    "US Open Pool Championship"
]
