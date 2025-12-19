from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional


class IDataManager(ABC):
    """Abstract base class for data management - Event Scheduler System."""

    @abstractmethod
    def connect(self) -> None:
        """Establish connection to the data source."""
        pass

    @abstractmethod
    def check_database_health(self) -> bool:
        """Check if database connection is active."""
        pass

    # ============================================
    # Admin Management
    # ============================================

    @abstractmethod
    def authenticate_admin(self, username: str, password: str) -> Dict[str, Any] | None:
        """Authenticate an admin user."""
        pass

    @abstractmethod
    def register_admin(self, username: str, email: str, password: str, full_name: str = "", created_by: int = None) -> bool:
        """Register a new admin user (only by existing admins)."""
        pass

    @abstractmethod
    def get_all_admins(self) -> List[Dict[str, Any]]:
        """Fetch all active admin users."""
        pass

    @abstractmethod
    def update_admin(self, admin_id: int, full_name: str = None, is_active: bool = None) -> bool:
        """Update admin information."""
        pass

    @abstractmethod
    def delete_admin(self, admin_id: int) -> bool:
        """Delete (deactivate) an admin account."""
        pass

    @abstractmethod
    def update_admin_with_password(self, admin_id: int, email: str, full_name: str, password: str) -> bool:
        """Update admin information including password."""
        pass

    # ============================================
    # Sports Management
    # ============================================

    @abstractmethod
    def add_sport(self, sport_name: str, description: str = "") -> bool:
        """Add a new sport to the database."""
        pass

    @abstractmethod
    def fetch_sports(self) -> List[Dict[str, Any]]:
        """Fetch list of available sports."""
        pass

    # ============================================
    # Leagues Management
    # ============================================

    @abstractmethod
    def add_league(self, league_obj: Dict[str, Any]) -> bool:
        """Add a new league to the database."""
        pass

    @abstractmethod
    def fetch_leagues(self, sport_id: int = None, status: str = None) -> List[Dict[str, Any]]:
        """Fetch leagues, optionally filtered by sport and status."""
        pass

    @abstractmethod
    def update_league_status(self, league_id: int, status: str, updated_by: int) -> bool:
        """Update league status (upcoming, active, completed)."""
        pass

    # ============================================
    # Teams Management
    # ============================================

    @abstractmethod
    def add_team(self, team_obj: Dict[str, Any]) -> bool:
        """Add a new team to the database."""
        pass

    @abstractmethod
    def fetch_teams(self, sport_id: int = None) -> List[Dict[str, Any]]:
        """Fetch teams, optionally filtered by sport."""
        pass

    @abstractmethod
    def fetch_team_by_id(self, team_id: int) -> Dict[str, Any]:
        """Fetch a specific team by ID."""
        pass

    # ============================================
    # Events (Schedule) Management
    # ============================================

    @abstractmethod
    def add_event(self, event_obj: Dict[str, Any]) -> bool:
        """Add a new event/game to the schedule."""
        pass

    @abstractmethod
    def fetch_events(self, league_id: int = None, status: str = None, start_date: str = None, end_date: str = None) -> List[Dict[str, Any]]:
        """Fetch events with optional filtering."""
        pass

    @abstractmethod
    # amazonq-ignore-next-line
    # amazonq-ignore-next-line
    def fetch_event_by_id(self, event_id: int) -> Dict[str, Any]:
        """Fetch a specific event by ID."""
        pass

    @abstractmethod
    def update_event(self, event_id: int, event_obj: Dict[str, Any], updated_by: int) -> bool:
        """Update event details (time, venue, status, etc)."""
        pass

    @abstractmethod
    def delete_event(self, event_id: int) -> bool:
        """Delete an event from the schedule."""
        pass

    @abstractmethod
    def update_event_status(self, event_id: int, status: str, updated_by: int) -> bool:
        """Update event status (scheduled, in_progress, completed, postponed, cancelled)."""
        pass

    # ============================================
    # Referees Management
    # ============================================

    @abstractmethod
    def add_referee(self, referee_obj: Dict[str, Any]) -> bool:
        """Add a new referee."""
        pass

    @abstractmethod
    def fetch_referees(self, sport_id: int = None, is_active: bool = True) -> List[Dict[str, Any]]:
        """Fetch referees, optionally filtered by sport."""
        pass

    @abstractmethod
    def fetch_referee_by_id(self, referee_id: int) -> Dict[str, Any]:
        """Fetch a specific referee by ID."""
        pass

    # ============================================
    # Event Assignments (Referee to Event)
    # ============================================

    @abstractmethod
    def assign_referee_to_event(self, assignment_obj: Dict[str, Any]) -> bool:
        """Assign a referee to an event."""
        pass

    @abstractmethod
    # amazonq-ignore-next-line
    # amazonq-ignore-next-line
    # amazonq-ignore-next-line
    def fetch_event_assignments(self, event_id: int) -> Dict[str, Any]:
        """Fetch referee assignments for an event."""
        pass

    @abstractmethod
    def update_event_assignment(self, assignment_id: int, assignment_obj: Dict[str, Any]) -> bool:
        """Update an event assignment."""
        pass

    # ============================================
    # Tournament Management
    # ============================================

    @abstractmethod
    def update_tournament_status(self, tournament_id: int, status: str, bracket_data: Dict[str, Any] | None = None) -> bool:
        """Update tournament status and optional bracket data (including winner)."""
        pass
