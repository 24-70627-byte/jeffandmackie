-- ============================================
-- League Scheduler Database Schema
-- Version: 2.0 - Converted to Event Scheduler
-- ============================================

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 COLLATE utf8mb4_unicode_ci */;

-- ============================================
-- Table: admin_users
-- ============================================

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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT IGNORE INTO `admin_users` (`id`, `username`, `email`, `password_hash`, `full_name`, `is_active`, `created_at`) VALUES
(1, 'admin', 'admin@example.com', '$2b$12$085Wof5xxJowjyK.wQh34OzOu92M/ezhg89cPUsYHBmGHTW1WLInW', 'System Admin', 1, '2025-12-02 11:38:18'),
(2, 'admin1', 'admin@gmail.com', '$2b$12$RCov5O6o3VA7BqQFynUwLOZvwMMRYvQjSUhwnhuj1VVgnlnamCQVu', 'Admin One', 1, '2025-12-02 11:39:53'),
(3, 'tashumi', 'tashumi@gmail.com', '$2b$12$MmfqoAWVTQ27.vTYYWt8HOHwseKz7UralRGVAT77uTbtUgC4eME.i', 'Tashumi', 1, '2025-12-02 12:06:50'),
(4, 'tashumi672', 'ruzzel@gmail.com', '$2b$12$cPAcBGhghFv7aMBbhoM0kegI3UjfW7MWj8iPKs.FAvbvVUR6NYNti', 'Ruzzel Badlis', 1, '2025-12-04 09:46:53'),
(5, 'test123', 'test123@gmail.com', '$2b$12$LPf0XBU5zQSamlWAUfipZunqAXB8rJajHJvo3iapQg58nG3fiWJmm', 'Test User', 1, '2025-12-04 23:17:34');

-- ============================================
-- Table: sports
-- ============================================

CREATE TABLE IF NOT EXISTS `sports` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(50) NOT NULL UNIQUE,
  `description` varchar(255),
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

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
(10, 'American Football', 'Gridiron Football');

-- ============================================
-- Table: leagues
-- ============================================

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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT IGNORE INTO `leagues` (`id`, `name`, `sport_id`, `season`, `status`, `start_date`, `end_date`, `created_by`) VALUES
(1, 'Premier League', 1, '2024-2025', 'active', '2024-08-15', '2025-05-30', 1),
(2, 'NBA', 2, '2024-2025', 'active', '2024-10-22', '2025-06-30', 1),
(3, 'F1 Championship', 3, '2025', 'upcoming', '2025-03-16', '2025-12-07', 1),
(4, 'FIVB World League', 5, '2025', 'active', '2025-05-01', '2025-07-15', 1),
(5, 'MLB', 6, '2025', 'active', '2025-03-28', '2025-09-29', 1),
(6, 'IPL', 7, '2025', 'upcoming', '2025-03-22', '2025-05-26', 1),
(7, 'NFL', 10, '2024-2025', 'active', '2024-09-05', '2025-02-09', 1);

-- ============================================
-- Table: teams
-- ============================================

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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT IGNORE INTO `teams` (`id`, `name`, `sport_id`, `city`, `created_by`) VALUES
-- Soccer Teams
(1, 'Arsenal', 1, 'London', 1),
(2, 'Chelsea', 1, 'London', 1),
(3, 'Liverpool', 1, 'Liverpool', 1),
(4, 'Manchester City', 1, 'Manchester', 1),
(5, 'Real Madrid', 1, 'Madrid', 1),
(6, 'Barcelona', 1, 'Barcelona', 1),
(7, 'Manchester United', 1, 'Manchester', 1),
(8, 'Bayern Munich', 1, 'Munich', 1),
(9, 'Paris Saint-Germain', 1, 'Paris', 1),
(10, 'Juventus', 1, 'Turin', 1),
-- Basketball Teams
(11, 'Lakers', 2, 'Los Angeles', 1),
(12, 'Celtics', 2, 'Boston', 1),
(13, 'Warriors', 2, 'San Francisco', 1),
(14, 'Bulls', 2, 'Chicago', 1),
(15, 'Heat', 2, 'Miami', 1),
(16, 'Nets', 2, 'Brooklyn', 1),
(17, 'Mavericks', 2, 'Dallas', 1),
(18, 'Bucks', 2, 'Milwaukee', 1),
-- Volleyball Teams
(19, 'Brazil National', 5, 'Brazil', 1),
(20, 'USA National', 5, 'United States', 1),
(21, 'Italy National', 5, 'Italy', 1),
(22, 'Poland National', 5, 'Poland', 1),
(23, 'Russia National', 5, 'Russia', 1),
(24, 'Japan National', 5, 'Japan', 1),
(25, 'China National', 5, 'China', 1),
(26, 'Serbia National', 5, 'Serbia', 1),
-- Baseball Teams
(27, 'Yankees', 6, 'New York', 1),
(28, 'Red Sox', 6, 'Boston', 1),
(29, 'Dodgers', 6, 'Los Angeles', 1),
(30, 'Cubs', 6, 'Chicago', 1),
(31, 'Giants', 6, 'San Francisco', 1),
(32, 'Astros', 6, 'Houston', 1),
(33, 'Braves', 6, 'Atlanta', 1),
(34, 'Cardinals', 6, 'St. Louis', 1),
-- Cricket Teams
(35, 'Mumbai Indians', 7, 'Mumbai', 1),
(36, 'Chennai Super Kings', 7, 'Chennai', 1),
(37, 'Royal Challengers', 7, 'Bangalore', 1),
(38, 'Kolkata Knight Riders', 7, 'Kolkata', 1),
(39, 'Delhi Capitals', 7, 'Delhi', 1),
(40, 'Rajasthan Royals', 7, 'Jaipur', 1),
-- American Football Teams
(41, 'Patriots', 10, 'New England', 1),
(42, 'Cowboys', 10, 'Dallas', 1),
(43, 'Packers', 10, 'Green Bay', 1),
(44, '49ers', 10, 'San Francisco', 1),
(45, 'Chiefs', 10, 'Kansas City', 1),
(46, 'Eagles', 10, 'Philadelphia', 1),
(47, 'Steelers', 10, 'Pittsburgh', 1),
(48, 'Rams', 10, 'Los Angeles', 1);

-- ============================================
-- Table: events (formerly games)
-- ============================================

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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT IGNORE INTO `events` (`id`, `league_id`, `sport_id`, `home_team_id`, `away_team_id`, `event_date`, `start_time`, `venue`, `status`, `created_by`) VALUES
-- Soccer Events
(1, 1, 1, 1, 2, '2025-01-15', '15:00:00', 'Emirates Stadium', 'scheduled', 1),
(2, 1, 1, 3, 4, '2025-01-16', '20:00:00', 'Anfield', 'scheduled', 1),
(3, 1, 1, 5, 6, '2025-01-18', '18:00:00', 'Santiago Bernabéu', 'scheduled', 1),
(4, 1, 1, 7, 8, '2025-01-20', '17:30:00', 'Old Trafford', 'scheduled', 1),
(5, 1, 1, 9, 10, '2025-01-22', '21:00:00', 'Parc des Princes', 'scheduled', 1),
-- Basketball Events
(6, 2, 2, 11, 12, '2025-01-20', '19:30:00', 'Crypto.com Arena', 'scheduled', 1),
(7, 2, 2, 13, 12, '2025-01-22', '20:00:00', 'Chase Center', 'scheduled', 1),
(8, 2, 2, 14, 15, '2025-01-24', '19:00:00', 'United Center', 'scheduled', 1),
(9, 2, 2, 16, 17, '2025-01-25', '20:30:00', 'Barclays Center', 'scheduled', 1),
(10, 2, 2, 18, 11, '2025-01-27', '18:00:00', 'Fiserv Forum', 'scheduled', 1),
-- Volleyball Events
(11, 4, 5, 19, 20, '2025-05-10', '14:00:00', 'Maracanãzinho', 'scheduled', 1),
(12, 4, 5, 21, 22, '2025-05-12', '16:00:00', 'PalaLottomatica', 'scheduled', 1),
(13, 4, 5, 23, 24, '2025-05-15', '18:00:00', 'Megasport Arena', 'scheduled', 1),
(14, 4, 5, 25, 26, '2025-05-18', '15:00:00', 'Capital Gymnasium', 'scheduled', 1),
-- Baseball Events
(15, 5, 6, 27, 28, '2025-04-05', '13:05:00', 'Yankee Stadium', 'scheduled', 1),
(16, 5, 6, 29, 30, '2025-04-07', '19:10:00', 'Dodger Stadium', 'scheduled', 1),
(17, 5, 6, 31, 32, '2025-04-10', '15:45:00', 'Oracle Park', 'scheduled', 1),
(18, 5, 6, 33, 34, '2025-04-12', '19:20:00', 'Truist Park', 'scheduled', 1),
-- Cricket Events
(19, 6, 7, 35, 36, '2025-03-25', '19:30:00', 'Wankhede Stadium', 'scheduled', 1),
(20, 6, 7, 37, 38, '2025-03-28', '15:30:00', 'M. Chinnaswamy Stadium', 'scheduled', 1),
(21, 6, 7, 39, 40, '2025-04-01', '19:30:00', 'Arun Jaitley Stadium', 'scheduled', 1),
-- American Football Events
(22, 7, 10, 41, 42, '2025-01-12', '13:00:00', 'Gillette Stadium', 'scheduled', 1),
(23, 7, 10, 43, 44, '2025-01-14', '16:30:00', 'Lambeau Field', 'scheduled', 1),
(24, 7, 10, 45, 46, '2025-01-19', '15:00:00', 'Arrowhead Stadium', 'scheduled', 1),
(25, 7, 10, 47, 48, '2025-01-21', '18:00:00', 'Acrisure Stadium', 'scheduled', 1);

-- ============================================
-- Table: referees
-- ============================================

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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- Table: event_assignments
-- ============================================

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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
