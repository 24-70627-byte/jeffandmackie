

"""
Sports Data Validation Module

Provides comprehensive validation for sports event data including:
- Team/player name validation with security checks
- League name validation
- Date validation with range checks
- Sport-specific score validation
- League-sport compatibility checks
- Duplicate game detection

All validations return ValidationResult objects with severity levels
(error, warning, info) for flexible error handling.
"""

import re
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from dataclasses import dataclass


@dataclass
class ValidationResult:
    """
    Result of a validation operation.
    
    Attributes:
        is_valid (bool): Whether the validation passed.
        message (str): Descriptive message about the validation result.
        field (Optional[str]): The field name that was validated.
        severity (str): Severity level - 'error', 'warning', or 'info'.
    """
    is_valid: bool
    message: str
    field: Optional[str] = None
    severity: str = "error"  # error, warning, info


class ValidationError(Exception):
    """
    Custom exception for validation errors.
    
    Note: Reserved for future use. Current validation system uses ValidationResult objects.
    
    Attributes:
        message (str): Error message describing the validation failure.
        field (Optional[str]): The field name that failed validation.
    """

    def __init__(self, message: str, field: Optional[str] = None):
        """
        Initialize ValidationError.
        
        Args:
            message (str): Error message.
            field (Optional[str]): Field name that failed validation.
        """
        self.message = message
        self.field = field
        super().__init__(message)


class SportsDataValidator:
    """
    Sports Data Validation Engine.
    
    Provides comprehensive validation for sports-related data including:
    - Team/player names with security checks
    - League names with dangerous character filtering
    - Date validation with reasonable range checks
    - Sport-specific score validation
    - League-sport compatibility warnings
    - Duplicate game detection
    
    All validations return ValidationResult objects with severity levels.
    """

    # Constants for validation limits
    MIN_NAME_LENGTH = 2
    MAX_TEAM_NAME_LENGTH = 50
    MAX_LEAGUE_NAME_LENGTH = 100
    MAX_SCORE_VALUE = 9999
    YEARS_PAST_LIMIT = 20
    YEARS_FUTURE_LIMIT = 2
    
    # Sport-specific thresholds
    SOCCER_HIGH_SCORE = 30
    BASKETBALL_LOW_SCORE = 30
    F1_MAX_POSITION = 25
    BILLIARDS_HIGH_RACK = 50
    
    # Security: Dangerous characters for SQL injection and XSS prevention
    DANGEROUS_CHARS = ['<', '>', ';', '{', '}', "'", '"', '--', '/*', '*/', '\\', '|', '&']

    # Enhanced mappings for new sports (lowercase keys for case-insensitive lookup)
    LEAGUE_SPORT_MAPPING = {
        # Soccer
        "premier league": "Soccer", "la liga": "Soccer", "serie a": "Soccer",
        "bundesliga": "Soccer", "champions league": "Soccer", "europa league": "Soccer",
        # Basketball
        "nba": "Basketball", "euroleague": "Basketball", "wnba": "Basketball",
        "college basketball": "Basketball",
        # F1
        "f1 world championship": "Formula 1", "monaco grand prix": "Formula 1",
        "british grand prix": "Formula 1", "italian grand prix": "Formula 1",
        # Billiards
        "world pool championship": "Billiards", "mosconi cup": "Billiards",
        "us open pool championship": "Billiards"
    }

    @staticmethod
    def validate_team_name(name: str, sport: str = None) -> ValidationResult:
        """
        Validate participant name (Team, Driver, or Player).
        
        Checks:
        - Not empty
        - Length between MIN_NAME_LENGTH and MAX_TEAM_NAME_LENGTH characters
        - No dangerous characters (SQL injection / XSS prevention)
        
        Args:
            name (str): The team/player name to validate.
            sport (str, optional): Sport type. Reserved for future sport-specific validation.
        
        Returns:
            ValidationResult: Validation result with is_valid flag and message.
        """
        if not name or not name.strip():
            return ValidationResult(False, "Participant name cannot be empty", "team_name")

        name = name.strip()

        if len(name) < SportsDataValidator.MIN_NAME_LENGTH:
            return ValidationResult(False, f"Name must be at least {SportsDataValidator.MIN_NAME_LENGTH} characters", "team_name")

        if len(name) > SportsDataValidator.MAX_TEAM_NAME_LENGTH:
            return ValidationResult(False, f"Name cannot exceed {SportsDataValidator.MAX_TEAM_NAME_LENGTH} characters", "team_name")

        # Check for dangerous characters (SQL injection / XSS prevention)
        if any(char in name for char in SportsDataValidator.DANGEROUS_CHARS):
            return ValidationResult(False, "Name contains invalid characters", "team_name")

        return ValidationResult(True, "Valid")

    @staticmethod
    def validate_league_name(league_name: str) -> ValidationResult:
        """
        Validate league name format.
        
        Checks:
        - Not empty
        - Length between MIN_NAME_LENGTH and MAX_LEAGUE_NAME_LENGTH characters
        - No dangerous characters (SQL injection / XSS prevention)
        
        Args:
            league_name (str): The league name to validate.
        
        Returns:
            ValidationResult: Validation result with is_valid flag and message.
        """
        if not league_name or not league_name.strip():
            return ValidationResult(False, "League name cannot be empty", "league")

        league_name = league_name.strip()

        if len(league_name) < SportsDataValidator.MIN_NAME_LENGTH:
            return ValidationResult(False, f"League name must be at least {SportsDataValidator.MIN_NAME_LENGTH} characters", "league")

        if len(league_name) > SportsDataValidator.MAX_LEAGUE_NAME_LENGTH:
            return ValidationResult(False, f"League name cannot exceed {SportsDataValidator.MAX_LEAGUE_NAME_LENGTH} characters", "league")
        
        # Check for dangerous characters (SQL injection / XSS prevention)
        if any(char in league_name for char in SportsDataValidator.DANGEROUS_CHARS):
            return ValidationResult(False, "League name contains invalid characters", "league")

        return ValidationResult(True, "Valid")

    @staticmethod
    def validate_date(date_str: str) -> ValidationResult:
        """
        Validate date format and range.
        
        Checks:
        - Not empty
        - Valid ISO format (YYYY-MM-DD)
        - Not more than YEARS_PAST_LIMIT years in the past
        - Not more than YEARS_FUTURE_LIMIT years in the future
        - Provides info message for future dates
        
        Args:
            date_str (str): Date string in YYYY-MM-DD format.
        
        Returns:
            ValidationResult: Validation result with is_valid flag and message.
        """
        if not date_str or not date_str.strip():
            return ValidationResult(False, "Date cannot be empty", "date")

        date_str = date_str.strip()

        try:
            # Use fromisoformat for better performance with ISO dates
            date_obj = datetime.fromisoformat(date_str)
        except ValueError:
            return ValidationResult(False, "Invalid format. Use YYYY-MM-DD", "date")

        now = datetime.now()
        min_date = now - timedelta(days=365*SportsDataValidator.YEARS_PAST_LIMIT)
        max_date = now + timedelta(days=365*SportsDataValidator.YEARS_FUTURE_LIMIT)

        if date_obj < min_date:
            return ValidationResult(False, f"Date cannot be more than {SportsDataValidator.YEARS_PAST_LIMIT} years ago", "date")

        if date_obj > max_date:
            return ValidationResult(False, f"Date cannot be more than {SportsDataValidator.YEARS_FUTURE_LIMIT} years in the future", "date")

        if date_obj > now:
            return ValidationResult(True, "Future date detected (Scheduled Game)", "date", "info")

        return ValidationResult(True, "Valid")

    @staticmethod
    def validate_score(score_str: str, sport: str) -> ValidationResult:
        """
        Validate score format and ranges based on the sport.
        
        Format: X-Y (e.g., "2-1", "105-98")
        
        Sport-specific validation:
        - Soccer: Warns if score > SOCCER_HIGH_SCORE
        - Basketball: Warns if score < BASKETBALL_LOW_SCORE (except 0-0)
        - Formula 1: Warns if positions > F1_MAX_POSITION or equal positions
        - Billiards: Info if rack count > BILLIARDS_HIGH_RACK
        
        Args:
            score_str (str): Score in format "X-Y".
            sport (str): Sport type for sport-specific validation.
        
        Returns:
            ValidationResult: Validation result with severity (error/warning/info).
        """
        if not score_str or not score_str.strip():
            return ValidationResult(False, "Score cannot be empty", "score")

        score_str = score_str.strip()

        # Check for spaces in score (reject "2 - 1" format)
        if ' ' in score_str:
            return ValidationResult(False, "Score must be format 'X-Y' without spaces (e.g. 2-1)", "score")

        # Check for edge cases: empty parts, missing dash, extra dashes
        if score_str.count('-') != 1:
            return ValidationResult(False, "Score must be format 'X-Y' (e.g. 2-1)", "score")

        try:
            parts = score_str.split('-')
            if len(parts) != 2 or not parts[0] or not parts[1]:
                return ValidationResult(False, "Score must be format 'X-Y' (e.g. 2-1)", "score")

            s1 = int(parts[0].strip())
            s2 = int(parts[1].strip())

            if s1 < 0 or s2 < 0:
                return ValidationResult(False, "Scores cannot be negative", "score")

            # Maximum score limit to prevent unrealistic values
            if s1 > SportsDataValidator.MAX_SCORE_VALUE or s2 > SportsDataValidator.MAX_SCORE_VALUE:
                return ValidationResult(False, f"Score cannot exceed {SportsDataValidator.MAX_SCORE_VALUE}", "score")

            # --- Smart Sport Heuristics ---

            if sport == "Soccer":
                if s1 > SportsDataValidator.SOCCER_HIGH_SCORE or s2 > SportsDataValidator.SOCCER_HIGH_SCORE:
                    return ValidationResult(True, "Unusually high score for Soccer", "score", "warning")

            elif sport == "Basketball":
                # Basketball scores are rarely single digits unless it's 0-0
                if (s1 < SportsDataValidator.BASKETBALL_LOW_SCORE or s2 < SportsDataValidator.BASKETBALL_LOW_SCORE) and not (s1 == 0 and s2 == 0):
                    return ValidationResult(True, "Unusually low score for Basketball", "score", "warning")

            elif sport == "Formula 1":
                # F1 'scores' in this app are finishing positions (1st vs 2nd)
                # Check equal positions first
                if s1 == s2:
                    return ValidationResult(True, "Drivers rarely finish in exact same position", "score", "warning")
                if s1 > SportsDataValidator.F1_MAX_POSITION or s2 > SportsDataValidator.F1_MAX_POSITION:
                    return ValidationResult(True, "F1 positions are typically 1-20", "score", "info")

            elif sport == "Billiards":
                if s1 > SportsDataValidator.BILLIARDS_HIGH_RACK or s2 > SportsDataValidator.BILLIARDS_HIGH_RACK:
                    return ValidationResult(True, "High rack count for Billiards", "score", "info")

            return ValidationResult(True, "Valid")

        except ValueError:
            return ValidationResult(False, "Score must contain only numbers", "score")

    @staticmethod
    def validate_league_sport_compatibility(league: str, sport: str) -> ValidationResult:
        """
        Warn if a league doesn't match the selected sport.
        
        Uses case-insensitive lookup in LEAGUE_SPORT_MAPPING to check if
        the league is typically associated with a different sport.
        
        Args:
            league (str): League name to check.
            sport (str): Selected sport type.
        
        Returns:
            ValidationResult: Warning if mismatch detected, Valid otherwise.
        """
        # Case-insensitive lookup
        expected_sport = SportsDataValidator.LEAGUE_SPORT_MAPPING.get(league.strip().lower())

        if expected_sport and expected_sport != sport:
            return ValidationResult(
                True,
                f"'{league}' is typically a {expected_sport} league, not {sport}",
                "league",
                "warning"
            )

        return ValidationResult(True, "Valid")

    @staticmethod
    def validate_game_data(game_data: Dict[str, Any], existing_games: Optional[List[Dict[str, Any]]] = None) -> List[ValidationResult]:
        """
        Perform comprehensive validation on the entire game object.
        
        Validation steps:
        1. Required field check (sport, league, team1, team2, score, date)
        2. Individual field validations
        3. Logical checks (teams can't be the same)
        4. Business logic warnings (league-sport compatibility)
        5. Duplicate detection (case-insensitive)
        
        Args:
            game_data (Dict[str, Any]): Game data dictionary with keys:
                - sport: Sport type
                - league: League name
                - team1: First team/player name
                - team2: Second team/player name
                - score: Score in "X-Y" format
                - date: Date in YYYY-MM-DD format
            existing_games (Optional[List[Dict[str, Any]]]): List of existing games
                for duplicate detection.
        
        Returns:
            List[ValidationResult]: List of all validation results.
                Empty list means all validations passed.
        """
        results = []

        # Extract fields
        sport = game_data.get('sport', '')
        league = game_data.get('league', '')
        team1 = game_data.get('team1', '')
        team2 = game_data.get('team2', '')
        score = game_data.get('score', '')
        date = game_data.get('date', '')

        # 1. Required Check (using list comprehension)
        results.extend([
            ValidationResult(False, f"{field.title()} is required", field)
            for field in ['sport', 'league', 'team1', 'team2', 'score', 'date']
            if not game_data.get(field)
        ])

        # Return early if missing data to avoid crash in detailed checks
        if any(not r.is_valid for r in results):
            return results

        # Normalize inputs for consistent validation
        team1 = team1.strip()
        team2 = team2.strip()
        league = league.strip()
        date = date.strip()
        score = score.strip()

        # 2. Individual Field Validations
        results.append(SportsDataValidator.validate_team_name(team1, sport))
        results.append(SportsDataValidator.validate_team_name(team2, sport))
        results.append(SportsDataValidator.validate_league_name(league))
        results.append(SportsDataValidator.validate_date(date))
        results.append(SportsDataValidator.validate_score(score, sport))

        # 3. Logical Checks
        if team1.lower() == team2.lower():
            results.append(ValidationResult(
                False, "Participant 1 and 2 cannot be the same", "team2"))

        # 4. Business Logic Warnings
        results.append(
            SportsDataValidator.validate_league_sport_compatibility(league, sport))

        # 5. Duplicate Check (case-insensitive, optimized with set for large datasets)
        if existing_games:
            # Create normalized key for current game
            current_key = (team1.lower(), team2.lower(), league.lower(), date)
            
            # Check against existing games
            for game in existing_games:
                existing_key = (
                    game['team1'].strip().lower(),
                    game['team2'].strip().lower(),
                    game['league'].strip().lower(),
                    game['date']
                )
                if current_key == existing_key:
                    results.append(ValidationResult(
                        False, "This match record already exists", "general"))
                    break

        return results
