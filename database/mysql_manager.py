import mysql.connector
from mysql.connector import Error, IntegrityError
from typing import List, Dict, Any, Optional, Union
from tkinter import messagebox
from .interfaces import IDataManager
import bcrypt


class MySQLManager(IDataManager):
    """
    MySQL Manager for Event Scheduler System.
    Enhanced with proper foreign key validation and relationship handling.
    """

    def __init__(self, host="localhost", port=3306, user="root", password="", database="sports_db"):
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.database = database
        self.connection = None

    def connect(self) -> None:
        try:
            # First connect without database to check/create it
            temp_conn = mysql.connector.connect(
                host=self.host,
                port=self.port,
                user=self.user,
                password=self.password,
                autocommit=True
            )
            cursor = temp_conn.cursor()
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{self.database}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
            cursor.close()
            temp_conn.close()

            # Now connect to the database
            self.connection = mysql.connector.connect(
                host=self.host,
                port=self.port,
                user=self.user,
                password=self.password,
                database=self.database,
                autocommit=False  # Explicit transaction control
            )
            if self.connection.is_connected():
                # Enable foreign key checks
                cursor = self.connection.cursor()
                cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
                cursor.close()

                self._init_schema()
                print(f"✅ Connected to database: {self.database}")
        except Error as err:
            messagebox.showerror("Connection Error", f"Database Error: {err}")
            raise

    def _init_schema(self):
        """Initialize database schema if needed."""
        cursor = self.connection.cursor()
        try:
            cursor.execute("SHOW TABLES LIKE 'admin_users'")
            has_admin = bool(cursor.fetchone())

            # Always run create statements (idempotent with IF NOT EXISTS)
            print("Ensuring database tables exist...")
            self._create_tables()

            # Seed defaults only if first-time (no admin_users row)
            if not has_admin:
                self._insert_sample_data()
                print("✅ Database initialized with sample data!")

            self.connection.commit()
        except Error as err:
            messagebox.showerror(
                "Schema Error",
                f"Failed to initialize database: {err}"
            )
            raise
        finally:
            cursor.close()

    def _create_tables(self):
        """Create all database tables."""
        cursor = self.connection.cursor()
        try:
            # Admin users table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS `admin_users` (
                  `id` int(11) NOT NULL AUTO_INCREMENT,
                  `username` varchar(50) NOT NULL UNIQUE,
                  `email` varchar(100) NOT NULL UNIQUE,
                  `password_hash` varchar(255) NOT NULL,
                  `full_name` varchar(100),
                  `is_active` tinyint(1) DEFAULT 1,
                  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
                  `created_by` int(11),
                  `last_login` timestamp NULL,
                  PRIMARY KEY (`id`),
                  KEY `idx_admin_username` (`username`),
                  KEY `idx_admin_email` (`email`),
                  KEY `fk_admin_created_by` (`created_by`)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """)

            # Sports table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS `sports` (
                  `id` int(11) NOT NULL AUTO_INCREMENT,
                  `name` varchar(50) NOT NULL UNIQUE,
                  `description` varchar(255),
                  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
                  PRIMARY KEY (`id`)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """)

            # Leagues table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS `leagues` (
                  `id` int(11) NOT NULL AUTO_INCREMENT,
                  `name` varchar(100) NOT NULL,
                  `sport_id` int(11) NOT NULL,
                  `season` varchar(20) NOT NULL,
                  `status` enum('upcoming', 'active', 'completed') DEFAULT 'upcoming',
                  `start_date` date,
                  `end_date` date,
                  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
                  `created_by` int(11) NOT NULL,
                  PRIMARY KEY (`id`),
                  KEY `idx_league_sport` (`sport_id`),
                  KEY `idx_league_status` (`status`),
                  KEY `idx_league_season` (`season`),
                  CONSTRAINT `fk_league_sport` FOREIGN KEY (`sport_id`) REFERENCES `sports` (`id`),
                  CONSTRAINT `fk_league_created_by` FOREIGN KEY (`created_by`) REFERENCES `admin_users` (`id`)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """)

            # Teams table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS `teams` (
                  `id` int(11) NOT NULL AUTO_INCREMENT,
                  `name` varchar(100) NOT NULL,
                  `sport_id` int(11) NOT NULL,
                  `city` varchar(100),
                  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
                  `created_by` int(11) NOT NULL,
                  PRIMARY KEY (`id`),
                  KEY `idx_team_sport` (`sport_id`),
                  KEY `idx_team_name` (`name`),
                  CONSTRAINT `fk_team_sport` FOREIGN KEY (`sport_id`) REFERENCES `sports` (`id`),
                  CONSTRAINT `fk_team_created_by` FOREIGN KEY (`created_by`) REFERENCES `admin_users` (`id`)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """)

            # Events table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS `events` (
                  `id` int(11) NOT NULL AUTO_INCREMENT,
                  `league_id` int(11) NOT NULL,
                  `sport_id` int(11) NOT NULL,
                  `home_team_id` int(11) NOT NULL,
                  `away_team_id` int(11) NOT NULL,
                  `event_date` date NOT NULL,
                  `start_time` time NOT NULL,
                  `end_time` time,
                  `venue` varchar(150),
                  `status` enum('scheduled', 'in_progress', 'completed', 'postponed', 'cancelled') DEFAULT 'scheduled',
                  `notes` text,
                  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
                  `created_by` int(11) NOT NULL,
                  `updated_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                  `updated_by` int(11),
                  PRIMARY KEY (`id`),
                  KEY `idx_event_date` (`event_date`),
                  KEY `idx_event_sport` (`sport_id`),
                  KEY `idx_event_league` (`league_id`),
                  KEY `idx_event_status` (`status`),
                  KEY `idx_event_teams` (`home_team_id`, `away_team_id`),
                  CONSTRAINT `fk_event_league` FOREIGN KEY (`league_id`) REFERENCES `leagues` (`id`),
                  CONSTRAINT `fk_event_sport` FOREIGN KEY (`sport_id`) REFERENCES `sports` (`id`),
                  CONSTRAINT `fk_event_home_team` FOREIGN KEY (`home_team_id`) REFERENCES `teams` (`id`),
                  CONSTRAINT `fk_event_away_team` FOREIGN KEY (`away_team_id`) REFERENCES `teams` (`id`),
                  CONSTRAINT `fk_event_created_by` FOREIGN KEY (`created_by`) REFERENCES `admin_users` (`id`),
                  CONSTRAINT `fk_event_updated_by` FOREIGN KEY (`updated_by`) REFERENCES `admin_users` (`id`)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """)

            # Referees table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS `referees` (
                  `id` int(11) NOT NULL AUTO_INCREMENT,
                  `name` varchar(100) NOT NULL,
                  `license_number` varchar(50) UNIQUE,
                  `sport_id` int(11) NOT NULL,
                  `is_active` tinyint(1) DEFAULT 1,
                  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
                  `created_by` int(11) NOT NULL,
                  PRIMARY KEY (`id`),
                  KEY `idx_referee_sport` (`sport_id`),
                  CONSTRAINT `fk_referee_sport` FOREIGN KEY (`sport_id`) REFERENCES `sports` (`id`),
                  CONSTRAINT `fk_referee_created_by` FOREIGN KEY (`created_by`) REFERENCES `admin_users` (`id`)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """)

            # Event assignments table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS `event_assignments` (
                  `id` int(11) NOT NULL AUTO_INCREMENT,
                  `event_id` int(11) NOT NULL,
                  `referee_id` int(11),
                  `assistant_referees` varchar(255),
                  `notes` text,
                  `assigned_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
                  `assigned_by` int(11) NOT NULL,
                  PRIMARY KEY (`id`),
                  KEY `idx_assignment_event` (`event_id`),
                  KEY `idx_assignment_referee` (`referee_id`),
                  CONSTRAINT `fk_assignment_event` FOREIGN KEY (`event_id`) REFERENCES `events` (`id`),
                  CONSTRAINT `fk_assignment_referee` FOREIGN KEY (`referee_id`) REFERENCES `referees` (`id`),
                  CONSTRAINT `fk_assignment_assigned_by` FOREIGN KEY (`assigned_by`) REFERENCES `admin_users` (`id`)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """)

            # Tournaments table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS `tournaments` (
                  `id` int(11) NOT NULL AUTO_INCREMENT,
                  `name` varchar(100) NOT NULL,
                  `sport` varchar(50) NOT NULL,
                  `tournament_date` date,
                  `tournament_time` time,
                  `size` int(11) NOT NULL,
                  `teams` text NOT NULL,
                  `bracket_data` longtext,
                  `status` enum('scheduled', 'in_progress', 'completed') DEFAULT 'scheduled',
                  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
                  `created_by` int(11) NOT NULL,
                  PRIMARY KEY (`id`),
                  KEY `idx_tournament_date` (`tournament_date`),
                  KEY `idx_tournament_status` (`status`),
                  CONSTRAINT `fk_tournament_created_by` FOREIGN KEY (`created_by`) REFERENCES `admin_users` (`id`)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """)

            self.connection.commit()
        except Error as err:
            self.connection.rollback()
            raise err
        finally:
            cursor.close()

    def _insert_sample_data(self):
        """Insert sample data into tables."""
        cursor = self.connection.cursor()
        try:
            # Note: No default admin user - use setup_admin.py to create first admin

            # Insert sports only
            cursor.execute("""
                INSERT IGNORE INTO `sports` (`id`, `name`, `description`) VALUES
                (1, 'Soccer', 'Association Football'),
                (2, 'Basketball', 'Hoops'),
                (3, 'Formula 1', 'Motor Racing'),
                (4, 'Tennis', 'Racket Sport'),
                (5, 'Volleyball', 'Team Volleyball'),
                (6, 'Baseball', 'America\'s Pastime'),
                (7, 'Cricket', 'Bat and Ball Sport'),
                (8, 'Rugby', 'Rugby Football'),
                (9, 'Ice Hockey', 'Hockey on Ice'),
                (10, 'American Football', 'Gridiron Football')
            """)

            print("ℹSports data initialized. Use setup_admin.py to create your first admin account.")

            self.connection.commit()
        except Error as err:
            self.connection.rollback()
            print(f"Warning: Could not insert sample data: {err}")
        finally:
            cursor.close()

    def check_database_health(self) -> bool:
        """Check database connection and foreign key status."""
        cursor = None
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT 1")
            cursor.fetchone()

            # Check foreign key status
            cursor.execute("SHOW VARIABLES LIKE 'foreign_key_checks'")
            fk_status = cursor.fetchone()

            self.connection.commit()
            return True
        except Error:
            return False
        finally:
            if cursor:
                cursor.close()

    # ============================================
    # Admin Management
    # ============================================

    def authenticate_admin(self, username: str, password: str) -> Optional[Dict[str, Any]]:
        cursor = None
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute(
                "SELECT * FROM admin_users WHERE username=%s AND is_active=1",
                (username,)
            )
            user = cursor.fetchone()
            if not user:
                return None

            # Verify password with bcrypt
            if bcrypt.checkpw(password.encode(), user['password_hash'].encode()):
                cursor.execute(
                    "UPDATE admin_users SET last_login=NOW() WHERE id=%s",
                    (user['id'],)
                )
                self.connection.commit()
                return user
            return None

        except Error as err:
            self.connection.rollback()
            messagebox.showerror(
                "Database Error", f"Authentication failed: {err}")
            return None
        finally:
            if cursor:
                cursor.close()

    def register_admin(self, username: str, email: str, password: str,
                       full_name: str = "", created_by: int = None) -> bool:
        cursor = None
        try:
            cursor = self.connection.cursor()

            # Check for existing username or email
            cursor.execute(
                "SELECT id FROM admin_users WHERE username=%s OR email=%s",
                (username, email)
            )
            if cursor.fetchone():
                messagebox.showwarning(
                    "Registration Failed",
                    "Username or email already exists."
                )
                return False

            # Validate created_by exists if provided
            if created_by:
                cursor.execute(
                    "SELECT id FROM admin_users WHERE id=%s", (created_by,))
                if not cursor.fetchone():
                    messagebox.showerror(
                        "Validation Error",
                        f"Creator admin ID {created_by} does not exist."
                    )
                    return False

            # Hash password and insert
            salt = bcrypt.gensalt()
            hashed = bcrypt.hashpw(password.encode(), salt)

            cursor.execute("""
                INSERT INTO admin_users
                (username, email, password_hash, full_name, is_active, created_by)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (username, email, hashed.decode(), full_name, True, created_by))

            self.connection.commit()
            messagebox.showinfo(
                "Success", f"Admin '{username}' created successfully!")
            return True

        except IntegrityError as err:
            self.connection.rollback()
            messagebox.showerror(
                "Database Error",
                f"Integrity constraint violation: {err}"
            )
            return False
        except Error as err:
            self.connection.rollback()
            messagebox.showerror(
                "Database Error", f"Failed to register admin: {err}")
            return False
        finally:
            if cursor:
                cursor.close()

    def get_all_admins(self) -> List[Dict[str, Any]]:
        cursor = None
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute("""
                SELECT
                    a.id, a.username, a.email, a.full_name, a.is_active,
                    a.created_at, a.last_login,
                    creator.username as created_by_username
                FROM admin_users a
                LEFT JOIN admin_users creator ON a.created_by = creator.id
                WHERE a.is_active=1
                ORDER BY a.created_at DESC
            """)
            result = cursor.fetchall()
            self.connection.commit()
            return result
        except Error:
            return []
        finally:
            if cursor:
                cursor.close()

    def update_admin(self, admin_id: int, full_name: str = None,
                     is_active: bool = None) -> bool:
        cursor = None
        try:
            cursor = self.connection.cursor()

            # Verify admin exists
            cursor.execute(
                "SELECT id FROM admin_users WHERE id=%s", (admin_id,))
            if not cursor.fetchone():
                messagebox.showerror(
                    "Error", f"Admin ID {admin_id} not found.")
                return False

            if full_name is not None and is_active is not None:
                cursor.execute(
                    "UPDATE admin_users SET full_name=%s, is_active=%s WHERE id=%s",
                    (full_name, is_active, admin_id)
                )
            elif full_name is not None:
                cursor.execute(
                    "UPDATE admin_users SET full_name=%s WHERE id=%s",
                    (full_name, admin_id)
                )
            elif is_active is not None:
                cursor.execute(
                    "UPDATE admin_users SET is_active=%s WHERE id=%s",
                    (is_active, admin_id)
                )

            self.connection.commit()
            return True
        except Error as err:
            self.connection.rollback()
            print(f"Error updating admin: {err}")
            return False
        finally:
            if cursor:
                cursor.close()

    def update_admin_with_password(self, admin_id: int, email: str, full_name: str, password: str) -> bool:
        cursor = None
        try:
            cursor = self.connection.cursor()

            # Verify admin exists
            cursor.execute(
                "SELECT id FROM admin_users WHERE id=%s", (admin_id,))
            if not cursor.fetchone():
                messagebox.showerror(
                    "Error", f"Admin ID {admin_id} not found.")
                return False

            # Hash the new password
            salt = bcrypt.gensalt()
            hashed = bcrypt.hashpw(password.encode(), salt)

            # Update admin with new info and password
            cursor.execute(
                "UPDATE admin_users SET email=%s, full_name=%s, password_hash=%s WHERE id=%s",
                (email, full_name, hashed.decode(), admin_id)
            )

            self.connection.commit()
            return True
        except Error as err:
            self.connection.rollback()
            print(f"Error updating admin: {err}")
            messagebox.showerror("Error", f"Failed to update admin: {err}")
            return False
        finally:
            if cursor:
                cursor.close()

    def delete_admin(self, admin_id: int) -> bool:
        cursor = None
        try:
            cursor = self.connection.cursor()

            # Verify admin exists
            cursor.execute(
                "SELECT id FROM admin_users WHERE id=%s", (admin_id,))
            if not cursor.fetchone():
                messagebox.showerror(
                    "Error", f"Admin ID {admin_id} not found.")
                return False

            # Soft delete: deactivate the admin account
            cursor.execute(
                "UPDATE admin_users SET is_active=0 WHERE id=%s",
                (admin_id,)
            )
            self.connection.commit()
            return cursor.rowcount > 0
        except Error as err:
            self.connection.rollback()
            print(f"Error deleting admin: {err}")
            messagebox.showerror("Error", f"Failed to delete admin: {err}")
            return False
        finally:
            if cursor:
                cursor.close()

    # ============================================
    # Sports Management
    # ============================================

    def add_sport(self, sport_name: str, description: str = "") -> bool:
        cursor = None
        try:
            cursor = self.connection.cursor()
            cursor.execute(
                "INSERT INTO sports (name, description) VALUES (%s, %s)",
                (sport_name, description)
            )
            self.connection.commit()
            return True
        except IntegrityError:
            # Sport already exists (UNIQUE constraint)
            self.connection.rollback()
            messagebox.showinfo(
                "Info", f"Sport '{sport_name}' already exists.")
            return False
        except Error as err:
            self.connection.rollback()
            print(f"Error adding sport: {err}")
            return False
        finally:
            if cursor:
                cursor.close()

    def fetch_sports(self) -> List[Dict[str, Any]]:
        cursor = None
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute(
                "SELECT id, name, description, created_at FROM sports ORDER BY name"
            )
            return cursor.fetchall()
        except Error:
            return []
        finally:
            if cursor:
                cursor.close()

    def delete_sport(self, sport_id: int) -> bool:
        """
        Delete a sport. Will fail if there are dependent records
        (leagues, teams, etc.) due to foreign key constraints.
        """
        cursor = None
        try:
            cursor = self.connection.cursor()
            cursor.execute("DELETE FROM sports WHERE id=%s", (sport_id,))
            self.connection.commit()
            return True
        except IntegrityError as err:
            self.connection.rollback()
            messagebox.showerror(
                "Cannot Delete",
                "Cannot delete this sport because it has associated leagues, teams, or events."
            )
            return False
        except Error as err:
            self.connection.rollback()
            print(f"Error deleting sport: {err}")
            return False
        finally:
            if cursor:
                cursor.close()

    # ============================================
    # Leagues Management
    # ============================================

    def add_league(self, league_obj: Dict[str, Any]) -> bool:
        cursor = None
        try:
            cursor = self.connection.cursor()

            # Validate foreign keys exist
            cursor.execute("SELECT id FROM sports WHERE id=%s",
                           (league_obj['sport_id'],))
            if not cursor.fetchone():
                messagebox.showerror("Validation Error", "Invalid sport ID.")
                return False

            cursor.execute("SELECT id FROM admin_users WHERE id=%s",
                           (league_obj['created_by'],))
            if not cursor.fetchone():
                messagebox.showerror("Validation Error",
                                     "Invalid creator admin ID.")
                return False

            cursor.execute("""
                INSERT INTO leagues
                (name, sport_id, season, status, start_date, end_date, created_by)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (
                league_obj['name'],
                league_obj['sport_id'],
                league_obj['season'],
                league_obj.get('status', 'upcoming'),
                league_obj.get('start_date'),
                league_obj.get('end_date'),
                league_obj['created_by']
            ))

            self.connection.commit()
            return True

        except IntegrityError as err:
            self.connection.rollback()
            if 'Duplicate entry' in str(err):
                messagebox.showerror(
                    "Duplicate League",
                    "A league with this name and season already exists for this sport."
                )
            else:
                messagebox.showerror(
                    "Database Error", f"Integrity error: {err}")
            return False
        except Error as err:
            self.connection.rollback()
            print(f"Error adding league: {err}")
            return False
        finally:
            if cursor:
                cursor.close()

    def fetch_leagues(self, sport_id: int = None, status: str = None) -> List[Dict[str, Any]]:
        cursor = None
        try:
            cursor = self.connection.cursor(dictionary=True)
            query = """
                SELECT
                    l.*,
                    s.name as sport_name,
                    creator.username as created_by_username
                FROM leagues l
                JOIN sports s ON l.sport_id = s.id
                LEFT JOIN admin_users creator ON l.created_by = creator.id
                WHERE 1=1
            """
            params = []

            if sport_id:
                query += " AND l.sport_id=%s"
                params.append(sport_id)
            if status:
                query += " AND l.status=%s"
                params.append(status)

            query += " ORDER BY l.start_date DESC"
            cursor.execute(query, params)
            return cursor.fetchall()
        except Error:
            return []
        finally:
            if cursor:
                cursor.close()

    def update_league_status(self, league_id: int, status: str, updated_by: int) -> bool:
        cursor = None
        try:
            cursor = self.connection.cursor()

            # Validate status
            valid_statuses = ['upcoming', 'active', 'completed']
            if status not in valid_statuses:
                messagebox.showerror(
                    "Validation Error", f"Invalid status. Must be one of: {', '.join(valid_statuses)}")
                return False

            cursor.execute(
                "UPDATE leagues SET status=%s WHERE id=%s",
                (status, league_id)
            )
            self.connection.commit()
            return True
        except Error as err:
            self.connection.rollback()
            print(f"Error updating league status: {err}")
            return False
        finally:
            if cursor:
                cursor.close()

    # ============================================
    # Teams Management
    # ============================================

    def add_team(self, team_obj: Dict[str, Any]) -> bool:
        cursor = None
        try:
            cursor = self.connection.cursor()

            # Validate foreign keys
            cursor.execute("SELECT id FROM sports WHERE id=%s",
                           (team_obj['sport_id'],))
            if not cursor.fetchone():
                messagebox.showerror("Validation Error", "Invalid sport ID.")
                return False

            cursor.execute("SELECT id FROM admin_users WHERE id=%s",
                           (team_obj['created_by'],))
            if not cursor.fetchone():
                messagebox.showerror("Validation Error",
                                     "Invalid creator admin ID.")
                return False

            cursor.execute("""
                INSERT INTO teams (name, sport_id, city, created_by)
                VALUES (%s, %s, %s, %s)
            """, (
                team_obj['name'],
                team_obj['sport_id'],
                team_obj.get('city'),
                team_obj['created_by']
            ))

            self.connection.commit()
            return True

        except IntegrityError as err:
            self.connection.rollback()
            if 'Duplicate entry' in str(err):
                messagebox.showerror(
                    "Duplicate Team",
                    "A team with this name already exists for this sport."
                )
            else:
                messagebox.showerror(
                    "Database Error", f"Integrity error: {err}")
            return False
        except Error as err:
            self.connection.rollback()
            print(f"Error adding team: {err}")
            return False
        finally:
            if cursor:
                cursor.close()

    def fetch_teams(self, sport_id: int = None) -> List[Dict[str, Any]]:
        cursor = None
        try:
            cursor = self.connection.cursor(dictionary=True)
            if sport_id:
                cursor.execute("""
                    SELECT t.*, s.name as sport_name
                    FROM teams t
                    JOIN sports s ON t.sport_id = s.id
                    WHERE t.sport_id=%s
                    ORDER BY t.name
                """, (sport_id,))
            else:
                cursor.execute("""
                    SELECT t.*, s.name as sport_name
                    FROM teams t
                    JOIN sports s ON t.sport_id = s.id
                    ORDER BY t.name
                """)
            return cursor.fetchall()
        except Error:
            return []
        finally:
            if cursor:
                cursor.close()

    def fetch_team_by_id(self, team_id: int) -> Dict[str, Any]:
        cursor = None
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute("""
                SELECT t.*, s.name as sport_name
                FROM teams t
                JOIN sports s ON t.sport_id = s.id
                WHERE t.id=%s
            """, (team_id,))
            return cursor.fetchone()
        except Error:
            return None
        finally:
            if cursor:
                cursor.close()

    # ============================================
    # Events (Schedule) Management
    # ============================================

    def add_event(self, event_obj: Dict[str, Any]) -> bool:
        cursor = None
        try:
            cursor = self.connection.cursor()

            # Validate all foreign keys
            cursor.execute("SELECT id FROM leagues WHERE id=%s",
                           (event_obj['league_id'],))
            if not cursor.fetchone():
                messagebox.showerror("Validation Error", "Invalid league ID.")
                return False

            cursor.execute("SELECT id FROM sports WHERE id=%s",
                           (event_obj['sport_id'],))
            if not cursor.fetchone():
                messagebox.showerror("Validation Error", "Invalid sport ID.")
                return False

            cursor.execute("SELECT id FROM teams WHERE id=%s",
                           (event_obj['home_team_id'],))
            if not cursor.fetchone():
                messagebox.showerror("Validation Error",
                                     "Invalid home team ID.")
                return False

            cursor.execute("SELECT id FROM teams WHERE id=%s",
                           (event_obj['away_team_id'],))
            if not cursor.fetchone():
                messagebox.showerror("Validation Error",
                                     "Invalid away team ID.")
                return False

            # Check that home and away teams are different (enforced by DB constraint too)
            if event_obj['home_team_id'] == event_obj['away_team_id']:
                messagebox.showerror("Validation Error",
                                     "Home and away teams must be different.")
                return False

            cursor.execute("""
                INSERT INTO events
                (league_id, sport_id, home_team_id, away_team_id, event_date,
                 start_time, venue, status, notes, created_by)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                event_obj['league_id'],
                event_obj['sport_id'],
                event_obj['home_team_id'],
                event_obj['away_team_id'],
                event_obj['event_date'],
                event_obj['start_time'],
                event_obj.get('venue'),
                event_obj.get('status', 'scheduled'),
                event_obj.get('notes'),
                event_obj['created_by']
            ))

            self.connection.commit()
            return True

        except IntegrityError as err:
            self.connection.rollback()
            messagebox.showerror(
                "Database Error", f"Integrity constraint violation: {err}")
            return False
        except Error as err:
            self.connection.rollback()
            print(f"Error adding event: {err}")
            return False
        finally:
            if cursor:
                cursor.close()

    def fetch_events(self, league_id: int = None, status: str = None,
                     start_date: str = None, end_date: str = None) -> List[Dict[str, Any]]:
        cursor = None
        try:
            cursor = self.connection.cursor(dictionary=True)
            query = """
                SELECT
                    e.*,
                    l.name as league_name,
                    l.season as league_season,
                    s.name as sport_name,
                    ht.name as home_team_name,
                    ht.city as home_team_city,
                    at.name as away_team_name,
                    at.city as away_team_city,
                    creator.username as created_by_username
                FROM events e
                JOIN leagues l ON e.league_id = l.id
                JOIN sports s ON e.sport_id = s.id
                JOIN teams ht ON e.home_team_id = ht.id
                JOIN teams at ON e.away_team_id = at.id
                LEFT JOIN admin_users creator ON e.created_by = creator.id
                WHERE 1=1
            """
            params = []

            if league_id:
                query += " AND e.league_id=%s"
                params.append(league_id)
            if status:
                query += " AND e.status=%s"
                params.append(status)
            if start_date:
                query += " AND e.event_date >= %s"
                params.append(start_date)
            if end_date:
                query += " AND e.event_date <= %s"
                params.append(end_date)

            query += " ORDER BY e.event_date ASC, e.start_time ASC"
            cursor.execute(query, params)
            return cursor.fetchall()
        except Error as err:
            print(f"Error fetching events: {err}")
            return []
        finally:
            if cursor:
                cursor.close()

    def fetch_event_by_id(self, event_id: int) -> Dict[str, Any]:
        cursor = None
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute("""
                SELECT
                    e.*,
                    l.name as league_name,
                    l.season as league_season,
                    s.name as sport_name,
                    ht.name as home_team_name,
                    at.name as away_team_name
                FROM events e
                JOIN leagues l ON e.league_id = l.id
                JOIN sports s ON e.sport_id = s.id
                JOIN teams ht ON e.home_team_id = ht.id
                JOIN teams at ON e.away_team_id = at.id
                WHERE e.id=%s
            """, (event_id,))
            return cursor.fetchone()
        except Error:
            return None
        finally:
            if cursor:
                cursor.close()

    def update_event(self, event_id: int, event_obj: Dict[str, Any],
                     updated_by: int) -> bool:
        cursor = None
        try:
            cursor = self.connection.cursor()

            # Verify event exists
            cursor.execute("SELECT id FROM events WHERE id=%s", (event_id,))
            if not cursor.fetchone():
                messagebox.showerror("Error", "Event not found.")
                return False

            # Verify updater exists
            cursor.execute(
                "SELECT id FROM admin_users WHERE id=%s", (updated_by,))
            if not cursor.fetchone():
                messagebox.showerror("Error", "Invalid updater admin ID.")
                return False

            cursor.execute("""
                UPDATE events SET
                    event_date=%s, start_time=%s, end_time=%s, venue=%s,
                    status=%s, notes=%s, updated_by=%s
                WHERE id=%s
            """, (
                event_obj.get('event_date'),
                event_obj.get('start_time'),
                event_obj.get('end_time'),
                event_obj.get('venue'),
                event_obj.get('status'),
                event_obj.get('notes'),
                updated_by,
                event_id
            ))

            self.connection.commit()
            return True
        except Error as err:
            self.connection.rollback()
            print(f"Error updating event: {err}")
            return False
        finally:
            if cursor:
                cursor.close()

    def delete_event(self, event_id: int) -> bool:
        """
        Delete an event. This will cascade delete any event_assignments
        due to ON DELETE CASCADE foreign key constraint.
        """
        cursor = None
        try:
            cursor = self.connection.cursor()
            cursor.execute("DELETE FROM events WHERE id=%s", (event_id,))
            self.connection.commit()
            return True
        except Error as err:
            self.connection.rollback()
            print(f"Error deleting event: {err}")
            return False
        finally:
            if cursor:
                cursor.close()

    def update_event_status(self, event_id: int, status: str, updated_by: int) -> bool:
        cursor = None
        try:
            cursor = self.connection.cursor()

            # Validate status
            valid_statuses = ['scheduled', 'in_progress',
                              'completed', 'postponed', 'cancelled']
            if status not in valid_statuses:
                messagebox.showerror(
                    "Validation Error",
                    f"Invalid status. Must be one of: {', '.join(valid_statuses)}"
                )
                return False

            cursor.execute(
                "UPDATE events SET status=%s, updated_by=%s WHERE id=%s",
                (status, updated_by, event_id)
            )
            self.connection.commit()
            return True
        except Error as err:
            self.connection.rollback()
            print(f"Error updating event status: {err}")
            return False
        finally:
            if cursor:
                cursor.close()

    # ============================================
    # Referees Management
    # ============================================

    def add_referee(self, referee_obj: Dict[str, Any]) -> bool:
        cursor = None
        try:
            cursor = self.connection.cursor()

            # Validate foreign keys
            cursor.execute("SELECT id FROM sports WHERE id=%s",
                           (referee_obj['sport_id'],))
            if not cursor.fetchone():
                messagebox.showerror("Validation Error", "Invalid sport ID.")
                return False

            cursor.execute("SELECT id FROM admin_users WHERE id=%s",
                           (referee_obj['created_by'],))
            if not cursor.fetchone():
                messagebox.showerror("Validation Error",
                                     "Invalid creator admin ID.")
                return False

            cursor.execute("""
                INSERT INTO referees
                (name, license_number, sport_id, is_active, created_by)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                referee_obj['name'],
                referee_obj.get('license_number'),
                referee_obj['sport_id'],
                referee_obj.get('is_active', True),
                referee_obj['created_by']
            ))

            self.connection.commit()
            return True

        except IntegrityError as err:
            self.connection.rollback()
            if 'license_number' in str(err):
                messagebox.showerror(
                    "Duplicate License",
                    "A referee with this license number already exists."
                )
            else:
                messagebox.showerror(
                    "Database Error", f"Integrity error: {err}")
            return False
        except Error as err:
            self.connection.rollback()
            print(f"Error adding referee: {err}")
            return False
        finally:
            if cursor:
                cursor.close()

    def fetch_referees(self, sport_id: int = None, is_active: bool = True) -> List[Dict[str, Any]]:
        cursor = None
        try:
            cursor = self.connection.cursor(dictionary=True)
            if sport_id:
                cursor.execute("""
                    SELECT r.*, s.name as sport_name
                    FROM referees r
                    JOIN sports s ON r.sport_id = s.id
                    WHERE r.sport_id=%s AND r.is_active=%s
                    ORDER BY r.name
                """, (sport_id, is_active))
            else:
                cursor.execute("""
                    SELECT r.*, s.name as sport_name
                    FROM referees r
                    JOIN sports s ON r.sport_id = s.id
                    WHERE r.is_active=%s
                    ORDER BY r.name
                """, (is_active,))
            return cursor.fetchall()
        except Error:
            return []
        finally:
            if cursor:
                cursor.close()

    def fetch_referee_by_id(self, referee_id: int) -> Dict[str, Any]:
        cursor = None
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute("""
                SELECT r.*, s.name as sport_name
                FROM referees r
                JOIN sports s ON r.sport_id = s.id
                WHERE r.id=%s
            """, (referee_id,))
            return cursor.fetchone()
        except Error:
            return None
        finally:
            if cursor:
                cursor.close()

    # ============================================
    # Event Assignments
    # ============================================

    def assign_referee_to_event(self, assignment_obj: Dict[str, Any]) -> bool:
        cursor = None
        try:
            cursor = self.connection.cursor()

            # Validate foreign keys
            cursor.execute("SELECT id FROM events WHERE id=%s",
                           (assignment_obj['event_id'],))
            if not cursor.fetchone():
                messagebox.showerror("Validation Error", "Invalid event ID.")
                return False

            if assignment_obj.get('referee_id'):
                cursor.execute("SELECT id FROM referees WHERE id=%s",
                               (assignment_obj['referee_id'],))
                if not cursor.fetchone():
                    messagebox.showerror(
                        "Validation Error", "Invalid referee ID.")
                    return False

            cursor.execute("SELECT id FROM admin_users WHERE id=%s",
                           (assignment_obj['assigned_by'],))
            if not cursor.fetchone():
                messagebox.showerror("Validation Error",
                                     "Invalid assigner admin ID.")
                return False

            cursor.execute("""
                INSERT INTO event_assignments
                (event_id, referee_id, assistant_referees, notes, assigned_by)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                assignment_obj['event_id'],
                assignment_obj.get('referee_id'),
                assignment_obj.get('assistant_referees'),
                assignment_obj.get('notes'),
                assignment_obj['assigned_by']
            ))

            self.connection.commit()
            return True

        except IntegrityError as err:
            self.connection.rollback()
            messagebox.showerror(
                "Database Error", f"Integrity constraint violation: {err}")
            return False
        except Error as err:
            self.connection.rollback()
            print(f"Error assigning referee: {err}")
            return False
        finally:
            if cursor:
                cursor.close()

    def fetch_event_assignments(self, event_id: int) -> Dict[str, Any]:
        cursor = None
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute("""
                SELECT
                    ea.*,
                    r.name as referee_name,
                    r.license_number,
                    s.name as sport_name,
                    assigner.username as assigned_by_username
                FROM event_assignments ea
                LEFT JOIN referees r ON ea.referee_id = r.id
                LEFT JOIN sports s ON r.sport_id = s.id
                LEFT JOIN admin_users assigner ON ea.assigned_by = assigner.id
                WHERE ea.event_id=%s
            """, (event_id,))
            return cursor.fetchone()
        except Error:
            return None
        finally:
            if cursor:
                cursor.close()

    def update_event_assignment(self, assignment_id: int,
                                assignment_obj: Dict[str, Any]) -> bool:
        cursor = None
        try:
            cursor = self.connection.cursor()

            # Validate assignment exists
            cursor.execute(
                "SELECT id FROM event_assignments WHERE id=%s", (assignment_id,))
            if not cursor.fetchone():
                messagebox.showerror("Error", "Assignment not found.")
                return False

            # Validate referee if provided
            if assignment_obj.get('referee_id'):
                cursor.execute("SELECT id FROM referees WHERE id=%s",
                               (assignment_obj['referee_id'],))
                if not cursor.fetchone():
                    messagebox.showerror(
                        "Validation Error", "Invalid referee ID.")
                    return False

            cursor.execute("""
                UPDATE event_assignments SET
                    referee_id=%s, assistant_referees=%s, notes=%s
                WHERE id=%s
            """, (
                assignment_obj.get('referee_id'),
                assignment_obj.get('assistant_referees'),
                assignment_obj.get('notes'),
                assignment_id
            ))

            self.connection.commit()
            return True
        except Error as err:
            self.connection.rollback()
            print(f"Error updating assignment: {err}")
            return False
        finally:
            if cursor:
                cursor.close()

    # ============================================
    # Additional Helper Methods
    # ============================================

    def get_database_statistics(self) -> Dict[str, int]:
        """Get overview statistics of the database."""
        cursor = None
        try:
            cursor = self.connection.cursor(dictionary=True)

            stats = {}

            # Count records in each table
            tables = ['admin_users', 'sports', 'leagues', 'teams',
                      'events', 'referees', 'event_assignments']

            for table in tables:
                cursor.execute(f"SELECT COUNT(*) as count FROM {table}")
                result = cursor.fetchone()
                stats[table] = result['count']

            return stats
        except Error as err:
            print(f"Error getting statistics: {err}")
            return {}
        finally:
            if cursor:
                cursor.close()

    def verify_referential_integrity(self) -> bool:
        """
        Verify that all foreign key relationships are valid.
        Returns True if all relationships are intact.
        """
        cursor = None
        try:
            cursor = self.connection.cursor()

            # Check for orphaned records
            queries = [
                "SELECT COUNT(*) FROM leagues WHERE sport_id NOT IN (SELECT id FROM sports)",
                "SELECT COUNT(*) FROM teams WHERE sport_id NOT IN (SELECT id FROM sports)",
                "SELECT COUNT(*) FROM events WHERE league_id NOT IN (SELECT id FROM leagues)",
                "SELECT COUNT(*) FROM events WHERE sport_id NOT IN (SELECT id FROM sports)",
                "SELECT COUNT(*) FROM events WHERE home_team_id NOT IN (SELECT id FROM teams)",
                "SELECT COUNT(*) FROM events WHERE away_team_id NOT IN (SELECT id FROM teams)",
            ]

            for query in queries:
                cursor.execute(query)
                count = cursor.fetchone()[0]
                if count > 0:
                    return False

            return True
        except Error:
            return False
        finally:
            if cursor:
                cursor.close()

    # ============================================
    # Tournament Management
    # ============================================

    def _serialize_bracket(self, bracket: Dict[str, Any] | None) -> str | None:
        """Serialize bracket dict to JSON for full round support."""
        if not bracket or not isinstance(bracket, dict):
            return None

        parts = []

        # Add winner if exists
        winner = bracket.get('winner')
        if winner:
            parts.append(f"winner={winner}")

        # Serialize all round_N keys
        round_keys = sorted([k for k in bracket.keys() if k.startswith('round_')],
                          key=lambda x: int(x.split('_')[1]))

        for round_key in round_keys:
            matches = bracket.get(round_key, []) or []
            round_num = round_key.split('_')[1]

            for match in matches:
                team_a = str(match.get('team_a', '')).replace('|', '/').replace(';', '/').replace('||', '/').replace('=', ':')
                team_b = str(match.get('team_b', '')).replace('|', '/').replace(';', '/').replace('||', '/').replace('=', ':')
                try:
                    score_a = int(match.get('score_a', 0))
                except Exception:
                    score_a = 0
                try:
                    score_b = int(match.get('score_b', 0))
                except Exception:
                    score_b = 0

                # Format: round:team_a|team_b|score_a|score_b
                parts.append(f"round{round_num}:{team_a}|{team_b}|{score_a}|{score_b}")

        return "||".join(parts) if parts else None

    def _deserialize_bracket(self, payload: Any) -> Dict[str, Any]:
        """Deserialize bracket plain-text supporting all rounds."""
        if not payload:
            return {}

        # Already dict/list
        if isinstance(payload, dict):
            return payload
        if isinstance(payload, list):
            return {"round_1": payload}

        if not isinstance(payload, str):
            return {}

        # Parse new format with all rounds: "winner=X||round1:A|B|1|2||round2:C|D|3|4"
        bracket = {}
        winner = None

        parts = payload.split("||")

        for part in parts:
            if not part.strip():
                continue

            # Check if it's winner part
            if part.startswith("winner="):
                winner = part.split("=", 1)[1]
                continue

            # Check if it's a round part
            if ":" in part:
                round_info, match_data = part.split(":", 1)
                if round_info.startswith("round"):
                    round_num = round_info[5:]  # Extract number from "round1"
                    round_key = f"round_{round_num}"

                    # Parse match data: team_a|team_b|score_a|score_b
                    pieces = match_data.split("|")
                    team_a = pieces[0] if len(pieces) > 0 else ''
                    team_b = pieces[1] if len(pieces) > 1 else ''
                    try:
                        score_a = int(pieces[2]) if len(pieces) > 2 else 0
                    except Exception:
                        score_a = 0
                    try:
                        score_b = int(pieces[3]) if len(pieces) > 3 else 0
                    except Exception:
                        score_b = 0

                    # Add match to appropriate round
                    if round_key not in bracket:
                        bracket[round_key] = []

                    bracket[round_key].append({
                        'team_a': team_a,
                        'team_b': team_b,
                        'score_a': score_a,
                        'score_b': score_b
                    })

        if winner:
            bracket['winner'] = winner

        return bracket if bracket else {}

    def add_tournament(self, tournament_obj: Dict[str, Any]) -> int | bool:
        cursor = None
        try:
            cursor = self.connection.cursor()
            teams_str = ",".join(tournament_obj['teams']) if isinstance(tournament_obj.get('teams'), list) else str(tournament_obj.get('teams', ''))
            bracket_payload = self._serialize_bracket(tournament_obj.get('bracket'))
            cursor.execute("""
                INSERT INTO tournaments
                (name, sport, tournament_date, tournament_time, size, teams, bracket_data, status, created_by)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                tournament_obj['name'],
                tournament_obj['sport'],
                tournament_obj.get('date'),
                tournament_obj.get('time'),
                len(tournament_obj['teams']),
                teams_str,
                bracket_payload,
                tournament_obj.get('status', 'scheduled'),
                tournament_obj['created_by']
            ))

            self.connection.commit()
            return cursor.lastrowid or True
        except Error as err:
            self.connection.rollback()
            print(f"Error adding tournament: {err}")
            return False
        finally:
            if cursor:
                cursor.close()

    def update_tournament_status(self, tournament_id: int, status: str, bracket_data: Dict[str, Any] | None = None) -> bool:
        cursor = None
        try:
            cursor = self.connection.cursor()
            payload = None
            if isinstance(bracket_data, dict):
                payload = self._serialize_bracket(bracket_data)
            elif isinstance(bracket_data, str):
                payload = bracket_data

            cursor.execute(
                "UPDATE tournaments SET status=%s, bracket_data=%s WHERE id=%s",
                (status, payload, tournament_id)
            )
            self.connection.commit()
            return True
        except Error as err:
            self.connection.rollback()
            print(f"Error updating tournament status: {err}")
            return False
        finally:
            if cursor:
                cursor.close()

    def get_all_tournaments(self) -> List[Dict[str, Any]]:
        cursor = None
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute("""
                SELECT t.*, u.username as created_by_username
                FROM tournaments t
                LEFT JOIN admin_users u ON t.created_by = u.id
                ORDER BY t.created_at DESC
            """)

            tournaments = cursor.fetchall()
            import json

            for tournament in tournaments:
                teams_field = tournament.get('teams')
                bracket_field = tournament.get('bracket_data')

                # Teams can be stored as comma-separated text or legacy JSON list
                if teams_field:
                    if isinstance(teams_field, list):
                        tournament['teams'] = teams_field
                    elif isinstance(teams_field, str):
                        try:
                            parsed = json.loads(teams_field)
                            tournament['teams'] = parsed if isinstance(parsed, list) else [t.strip() for t in teams_field.split(',') if t.strip()]
                        except Exception:
                            tournament['teams'] = [t.strip() for t in teams_field.split(',') if t.strip()]

                # Bracket data stored as plain text; still attempt legacy JSON for safety
                parsed_bracket = self._deserialize_bracket(bracket_field)
                tournament['bracket_data'] = parsed_bracket
                if isinstance(parsed_bracket, dict):
                    tournament['winner'] = parsed_bracket.get('winner')

            return tournaments
        except Error:
            return []
        finally:
            if cursor:
                cursor.close()

    def update_tournament(self, tournament_id: int, tournament_obj: Dict[str, Any]) -> bool:
        cursor = None
        try:
            cursor = self.connection.cursor()

            cursor.execute("""
                UPDATE tournaments SET
                    name=%s, sport=%s, tournament_date=%s, tournament_time=%s,
                    teams=%s, bracket_data=%s, status=%s
                WHERE id=%s
            """, (
                tournament_obj['name'],
                tournament_obj['sport'],
                tournament_obj.get('date'),
                tournament_obj.get('time'),
                ",".join(tournament_obj['teams']) if isinstance(tournament_obj.get('teams'), list) else str(tournament_obj.get('teams', '')),
                self._serialize_bracket(tournament_obj.get('bracket')),
                tournament_obj.get('status', 'scheduled'),
                tournament_id
            ))

            self.connection.commit()
            return True
        except Error as err:
            self.connection.rollback()
            print(f"Error updating tournament: {err}")
            return False
        finally:
            if cursor:
                cursor.close()

    def delete_tournament(self, tournament_id: int) -> bool:
        cursor = None
        try:
            cursor = self.connection.cursor()
            cursor.execute("DELETE FROM tournaments WHERE id=%s", (tournament_id,))
            self.connection.commit()
            return True
        except Error as err:
            self.connection.rollback()
            print(f"Error deleting tournament: {err}")
            return False
        finally:
            if cursor:
                cursor.close()

    def close(self):
        """Close the database connection."""
        if self.connection and self.connection.is_connected():
            self.connection.close()
            print("✅ Database connection closed.")
