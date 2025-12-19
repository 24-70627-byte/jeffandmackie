from abc import ABC, abstractmethod
from datetime import datetime
from typing import Optional, Dict, Any


class Event:
    """Represents a scheduled event (game, match, race, etc)."""

    def __init__(self, event_id: int, league_id: int, sport_id: int,
                 home_team_id: int, away_team_id: int,
                 event_date: str, start_time: str,
                 venue: str = None, status: str = "scheduled",
                 notes: str = None, created_by: int = None):
        self.event_id = event_id
        self.league_id = league_id
        self.sport_id = sport_id
        self.home_team_id = home_team_id
        self.away_team_id = away_team_id
        self.event_date = event_date
        self.start_time = start_time
        self.venue = venue
        self.status = status
        self.notes = notes
        self.created_by = created_by

    def __repr__(self):
        return f"Event(id={self.event_id}, {self.event_date} {self.start_time} - Status: {self.status})"


class League:
    """Represents a sports league or tournament."""

    def __init__(self, league_id: int, name: str, sport_id: int,
                 season: str, status: str = "upcoming",
                 start_date: Optional[str] = None,
                 end_date: Optional[str] = None):
        self.league_id = league_id
        self.name = name
        self.sport_id = sport_id
        self.season = season
        self.status = status
        self.start_date = start_date
        self.end_date = end_date

    @property
    def is_active(self) -> bool:
        return self.status == "active"

    @property
    def is_upcoming(self) -> bool:
        return self.status == "upcoming"

    def __repr__(self):
        return f"League(name={self.name}, season={self.season}, status={self.status})"


class Team:
    """Represents a team or participant."""

    def __init__(self, team_id: int, name: str, sport_id: int,
                 city: str = None):
        self.team_id = team_id
        self.name = name
        self.sport_id = sport_id
        self.city = city

    def __repr__(self):
        return f"Team(name={self.name}, city={self.city})"


class Sport:
    """Represents a sport type."""

    def __init__(self, sport_id: int, name: str, description: str = None):
        self.sport_id = sport_id
        self.name = name
        self.description = description

    def __repr__(self):
        return f"Sport(name={self.name})"


class Referee:
    """Represents a referee/official."""

    def __init__(self, referee_id: int, name: str, sport_id: int,
                 license_number: str = None, is_active: bool = True):
        self.referee_id = referee_id
        self.name = name
        self.sport_id = sport_id
        self.license_number = license_number
        self.is_active = is_active

    def __repr__(self):
        return f"Referee(name={self.name}, sport_id={self.sport_id}, license={self.license_number})"


class EventAssignment:
    """Represents an assignment of referees to an event."""

    def __init__(self, assignment_id: int, event_id: int,
                 referee_id: Optional[int] = None,
                 assistant_referees: Optional[str] = None,
                 notes: str = None):
        self.assignment_id = assignment_id
        self.event_id = event_id
        self.referee_id = referee_id
        self.assistant_referees = assistant_referees
        self.notes = notes

    def __repr__(self):
        return f"EventAssignment(event_id={self.event_id}, referee_id={self.referee_id})"


# Event Status Constants
class EventStatus:
    """Constants for event statuses."""
    SCHEDULED = "scheduled"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    POSTPONED = "postponed"
    CANCELLED = "cancelled"

    ALL_STATUSES = [SCHEDULED, IN_PROGRESS, COMPLETED, POSTPONED, CANCELLED]


# League Status Constants
class LeagueStatus:
    """Constants for league statuses."""
    UPCOMING = "upcoming"
    ACTIVE = "active"
    COMPLETED = "completed"

    ALL_STATUSES = [UPCOMING, ACTIVE, COMPLETED]


def validate_event_status(status: str) -> bool:
    """Validate if a status is a valid event status."""
    return status in EventStatus.ALL_STATUSES


def validate_league_status(status: str) -> bool:
    """Validate if a status is a valid league status."""
    return status in LeagueStatus.ALL_STATUSES


def validate_event_date(event_date: str) -> bool:
    """Validate if event_date is in correct format (YYYY-MM-DD)."""
    try:
        datetime.strptime(event_date, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def validate_time_format(time_str: str) -> bool:
    """Validate if time_str is in correct format (HH:MM)."""
    try:
        datetime.strptime(time_str, "%H:%M")
        return True
    except ValueError:
        return False
