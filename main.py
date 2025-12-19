"""
Sports Management Dashboard - Main Entry Point

A secure GUI application for managing sports games with admin authentication.
Built using Object-Oriented Programming principles with Tkinter UI.


"""

import sys
import os
import tkinter as tk
from tkinter import messagebox

# Add current directory to path to ensure imports work correctly
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from config.settings import DATABASE_CONFIG, APP_CONFIG
    from ui.main_application import MainApplication
    from database.mysql_manager import MySQLManager
    from ui.login_window import LoginWindow
except ImportError as e:
    print(f"Startup Error: {e}")
    print("Please run this script from the project root directory.")
    sys.exit(1)


def main():
    """
    Main application entry point.

    Initializes database connection, shows login window first,
    and then launches the main GUI application after successful login.
    """
    try:
        # Initialize database manager
        data_manager = MySQLManager(**DATABASE_CONFIG)

        try:
            data_manager.connect()
        except Exception as conn_err:
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror(
                "Database Connection Failed",
                f"Cannot connect to MySQL database.\n\n"
                f"Please ensure:\n"
                f"1. XAMPP MySQL is running\n"
                f"2. MySQL is listening on port {DATABASE_CONFIG.get('port', 3306)}\n"
                f"3. Database credentials are correct\n\n"
                f"Error: {str(conn_err)}"
            )
            root.destroy()
            sys.exit(1)

        # Check database health
        if not data_manager.check_database_health():
            raise Exception(
                "Database health check failed. Please check your MySQL server.")

        # Check if any admin users exist
        admins = data_manager.get_all_admins()
        if not admins:
            root = tk.Tk()
            root.withdraw()
            result = messagebox.askokcancel(
                "No Admin Users Found",
                "No admin users exist in the database.\n\n"
                "You need to create an admin account first.\n\n"
                "Please run: python setup_admin.py\n\n"
                "Click OK to exit."
            )
            root.destroy()
            sys.exit(0)

        # Create the main application (hidden initially)
        app = MainApplication(data_manager)
        app.withdraw()  # hide until login succeeds

        # Show login window
        def on_login_success(user):
            app.current_user = user
            app.deiconify()  # show main app
            app.show_view("dashboard")

        login = LoginWindow(app, data_manager, on_login_success)
        login.focus_set()
        login.grab_set()

        # Start the main loop
        app.run()

    except Exception as e:
        try:
            root = tk.Tk()
            root.withdraw()
            error_msg = str(e)

            # Provide helpful error messages
            if "Can't connect" in error_msg or "Connection refused" in error_msg:
                error_msg = (
                    "Cannot connect to MySQL database.\n\n"
                    "Please ensure:\n"
                    "1. XAMPP MySQL is running\n"
                    "2. MySQL is listening on port 3306\n"
                    "3. Firewall is not blocking MySQL\n\n"
                    f"Technical details: {error_msg}"
                )
            elif "Access denied" in error_msg:
                error_msg = (
                    "MySQL access denied.\n\n"
                    "Please check your database credentials:\n"
                    "1. Check config/settings.py\n"
                    "2. Or set environment variables (DB_USER, DB_PASSWORD)\n\n"
                    f"Technical details: {error_msg}"
                )

            messagebox.showerror(
                "Application Error",
                f"Failed to start application:\n\n{error_msg}"
            )
            root.destroy()
        except:
            print(f"CRITICAL ERROR: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
