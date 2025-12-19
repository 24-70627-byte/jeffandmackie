# Sports Management Dashboard
A secure, modern GUI for scheduling events and tournaments with strong validation and admin authentication.

## Architecture Overview

This application highlights core OOP principles:

### 1. Abstraction (Database Layer)
- `IDataManager` defines the database interface
- `MySQLManager` provides the MySQL implementation
- Database details stay hidden from the UI, making swaps simple

### 2. Inheritance (GUI Layer)
- `MainApplication(tk.Tk)`: main window controller
- Frame-based views for scheduler, analytics, search, tournament management
- Reusable, encapsulated GUI components

### 3. Polymorphism (Data Logic)
- `Sport` base class with `validate_score()`
- Subclasses (e.g., `Soccer`, `Basketball`) override validation rules
- Different sports share a uniform interface

### 4. Security (Authentication)
- bcrypt password hashing
- Admin registration and login
- Session awareness and basic access control
- Input validation across login and admin flows

## Installation and Setup


#### MySQL Setup (XAMPP)
1. Download and install [XAMPP](https://www.apachefriends.org/)
2. Start XAMPP Control Panel
3. Start the **MySQL** module (click "Start")
4. The application uses default XAMPP settings:
   - Host: `localhost`
   - Port: `3306`
   - User: `root`
   - Password: `[empty]`

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Setup MySQL Database

#### Option A: Automatic Setup (Recommended)
```bash
# Make sure XAMPP MySQL is running, then run:
python main.py
```
The application will automatically create the required database tables.

#### Option B: Manual SQL Import (Alternative)
If you prefer to manually import the database schema:

1. **Start XAMPP MySQL**:
   - Open XAMPP Control Panel
   - Click "Start" for MySQL module
   - Wait for MySQL to turn green

2. **Open phpMyAdmin**:
   - Click "Admin" button next to MySQL in XAMPP
   - Or visit: `http://localhost/phpmyadmin`

3. **Create Database**:
   - Click "New" in the left sidebar
   - Database name: `sports_db`
   - Collation: `utf8mb4_unicode_ci`
   - Click "Create"

4. **Import SQL File**:
   - Select `sports_db` from the left sidebar
   - Click "Import" tab at the top
   - Click "Choose File" and select `sports_db.sql`
   - Click "Go" to import

5. **Verify Import**:
   - Check that `admin_users` and `games` tables were created
   - The database should contain sample data:
     - **Admin User**: username `admin`, email `admin@example.com`
     - **Sample Games**: Pre-loaded sports games for testing

**Note**: The imported admin user has a hashed password. You'll need to reset it using the application or create a new admin account.

### 3. Create Admin Account

#### Option A: Use Setup Script (Recommended for fresh installs)
```bash
python setup_admin.py
```
This interactive script will:
- Prompt for username, email, and password
- Validate password strength requirements
- Create the admin user in the database

#### Option B: Use Imported Admin Account
If you imported the SQL file, you can use the pre-created admin account:
- **Username**: `admin`
- **Email**: `admin@example.com`
- **Note**: Password needs to be reset using the application

#### Password Requirements (for new accounts):
- Minimum 8 characters
- At least one uppercase letter
- At least one lowercase letter
- At least one number
- At least one special character

### 4. Run the Application
```bash
python main.py
```

**Login Process**:
- Use the credentials created in steps 2 or 3
- The login window appears automatically
- Click "Register" to create additional admin accounts

**Authentication Features**:
- Secure password hashing with bcrypt
- Session-aware admin access
- Multiple admin support
- Input validation on login and signup

## Key Features (no emoji)

### Modern UI
- Dark theme with clear typography
- Card-style analytics, searchable tables, sidebar navigation
- Responsive layouts sized for desktop use

### Event Scheduler
- Create, edit, duplicate, reschedule, and cancel events
- Filters by league and status; double-click to edit
- Conflict checks: past-date block, duplicate match on same day, team and venue conflicts, fatigue warnings, unusual time warnings

### Tournament Manager
- Create brackets from team selections with auto-advancing rounds
- Edit scores per round; winner auto-detected
- Conflict checks: no duplicate teams, no past tournaments, no far-future dates (>2 years), league must match sport, warns if selected teams already play that day/time

### Validation and Integrity
- Strong password and username rules
- Team/league name validation with dangerous character checks
- Date and time range checks; weekday/work-hour guidance
- Sport consistency: league sport matches team sport; teams must share a sport
- Duplicate prevention for events and tournaments

### Analytics
- Overview cards for events, leagues, sports, and teams
- Status breakdowns and trend views

### Admin Management
- Create, edit, and deactivate admins
- Prevent self-deletion and last-admin deletion

## Usage

### Getting Started
1) Launch the app: `python main.py`
2) On first run, database tables are created automatically

### Adding Events
- Use the Add Event dialog in the scheduler
- Required: league, sport, home team, away team, date, time
- Validation will block past dates, duplicate fixtures, team/venue conflicts, and sport mismatches

### Managing Events
- Filter by league and status; search and sort in the table
- Double-click to edit; bulk actions for delete, reschedule, status changes

### Managing Tournaments
- Open Tournament view, create a tournament with teams
- Scores can be entered round by round; bracket auto-advances
- Conflicts checked against existing events to avoid overbooking

### Analytics
- Open Analytics view for overview stats and simple charts

## Code Structure

```
sports-management-dashboard/
├── main.py                     # Application entry point
├── requirements.txt            # Dependencies
├── README.md                   # Documentation
├── config/                     # Configuration management
│   └── settings.py             # Database settings
├── database/                   # Database layer (abstraction + implementation)
│   ├── interfaces.py           # IDataManager abstract base class
│   └── mysql_manager.py        # MySQLManager concrete implementation
├── models/                     # Business logic (sports, validation helpers)
│   └── sports.py
├── ui/                         # User interface views
│   ├── main_application.py     # Shell and navigation
│   ├── event_scheduler.py      # Event scheduling UI and validations
│   ├── tournament_scheduler_db.py # Tournament scheduling and brackets
│   ├── analytics.py            # Analytics cards and summaries
│   ├── admin_management.py     # Admin CRUD
│   ├── login_window.py         # Admin login modal
│   └── search_filter.py        # Search/filter UI
└── utils/                      # Utilities
   ├── auth.py                 # Authentication helpers
   └── validation.py           # Validation engine
```

## Customization

- Add sports: extend `Sport` subclasses with sport-specific validation
- Swap database: implement a new `IDataManager` backend
- Extend UI: add new Frame subclasses or views as needed

## OOP Concepts in Action

- Abstraction: `self.data_manager.add_event(event_obj)` keeps UI separate from persistence
- Inheritance: Frame-based views reuse styling and layout helpers
- Polymorphism: `sport_obj.validate_score(score)` adapts per sport
