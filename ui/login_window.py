"""Login modal for admins with remember-me and basic validation for students to follow."""

import tkinter as tk
from tkinter import ttk, messagebox
from database.interfaces import IDataManager
import re
import json
import os


class LoginWindow(tk.Toplevel):
    """Enhanced login window with modern design and validation."""

    def __init__(self, parent, data_manager: IDataManager, success_callback):
        super().__init__(parent)
        self.parent = parent
        self.data_manager = data_manager
        self.success_callback = success_callback
        self.login_attempts = 0
        self.max_attempts = 5

        self.title("Admin Login - Event Scheduler")
        self.geometry("450x550")
        self.configure(bg="#0d1b1a")
        self.resizable(False, False)

        # Center window on parent
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() // 2) - (450 // 2)
        y = parent.winfo_y() + (parent.winfo_height() // 2) - (550 // 2)
        self.geometry(f"+{x}+{y}")

        self.remember_file = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "config",
            "remember_me.json"
        )

        self.grab_set()
        self._build_ui()
        self._load_remembered()

        # Bind Enter key to login
        self.bind('<Return>', lambda e: self.login())

    def _build_ui(self):
        """Construct the login form layout, header, and buttons."""
        # Header
        header_frame = tk.Frame(self, bg="#00acc1", height=80)
        header_frame.pack(fill=tk.X)

        title_label = tk.Label(
            header_frame,
            text="📅 Event Scheduler",
            fg="white",
            bg="#00acc1",
            font=("Segoe UI", 18, "bold")
        )
        title_label.pack(pady=(15, 5))

        subtitle_label = tk.Label(
            header_frame,
            text="Admin Login Portal",
            fg="#e0f2f1",
            bg="#00acc1",
            font=("Segoe UI", 10)
        )
        subtitle_label.pack(pady=(0, 15))

        # Main content frame
        content_frame = tk.Frame(self, bg="#0d1b1a")
        content_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=30)

        # Username section
        username_label = tk.Label(
            content_frame,
            text="👤 Username",
            fg="#00acc1",
            bg="#0d1b1a",
            font=("Segoe UI", 11, "bold")
        )
        username_label.pack(anchor=tk.W, pady=(0, 5))

        self.username_var = tk.StringVar()
        username_entry = tk.Entry(
            content_frame,
            textvariable=self.username_var,
            width=35,
            font=("Segoe UI", 11),
            bg="#1e1e1e",
            fg="white",
            insertbackground="white",
            relief=tk.FLAT,
            bd=0
        )
        username_entry.pack(pady=(0, 15), ipady=10)
        username_entry.focus()

        # Password section
        password_label = tk.Label(
            content_frame,
            text="🔒 Password",
            fg="#00acc1",
            bg="#0d1b1a",
            font=("Segoe UI", 11, "bold")
        )
        password_label.pack(anchor=tk.W, pady=(0, 5))

        self.password_var = tk.StringVar()
        password_entry = tk.Entry(
            content_frame,
            textvariable=self.password_var,
            width=35,
            font=("Segoe UI", 11),
            bg="#1e1e1e",
            fg="white",
            insertbackground="white",
            show="●",
            relief=tk.FLAT,
            bd=0
        )
        password_entry.pack(pady=(0, 15), ipady=10)

        # Remember me (optional future feature)
        remember_frame = tk.Frame(content_frame, bg="#0d1b1a")
        remember_frame.pack(fill=tk.X, pady=(0, 20))

        self.remember_var = tk.BooleanVar(value=False)
        remember_check = tk.Checkbutton(
            remember_frame,
            text="Remember me",
            variable=self.remember_var,
            bg="#0d1b1a",
            fg="#00acc1",
            selectcolor="#1e1e1e",
            activebackground="#0d1b1a",
            activeforeground="#00acc1",
            font=("Segoe UI", 10)
        )
        remember_check.pack(anchor=tk.W)

        # Login button
        login_btn = tk.Button(
            content_frame,
            text="🔓 LOGIN",
            command=self.login,
            font=("Segoe UI", 12, "bold"),
            bg="#00acc1",
            fg="#0d1b1a",
            relief=tk.FLAT,
            bd=0,
            cursor="hand2",
            activebackground="#00bcd4",
            activeforeground="#0d1b1a"
        )
        login_btn.pack(fill=tk.X, pady=(20, 10), ipady=12)

        # Status label
        self.status_label = tk.Label(
            content_frame,
            text="",
            fg="#ff6b6b",
            bg="#0d1b1a",
            font=("Segoe UI", 9)
        )
        self.status_label.pack(anchor=tk.W, pady=(10, 0))

        # Footer info
        footer_frame = tk.Frame(self, bg="#1a2625")
        footer_frame.pack(side=tk.BOTTOM, fill=tk.X)


    def login(self):
        """Handle login with enhanced validation and error handling."""
        username = self.username_var.get().strip()
        password = self.password_var.get()

        # Clear previous status
        self.status_label.config(text="")

        # Validation
        if not username or not password:
            self.status_label.config(text="⚠ Both fields are required")
            messagebox.showwarning(
                "Validation Error", "Please enter both username and password.")
            self.password_var.set("")  # Clear password field
            return

        if len(username) < 3:
            self.status_label.config(
                text="⚠ Username must be at least 3 characters")
            messagebox.showwarning(
                "Validation Error", "Username must be at least 3 characters.")
            return

        # amazonq-ignore-next-line
        # amazonq-ignore-next-line
        if len(password) < 5:
            self.status_label.config(text="⚠ Invalid credentials")
            messagebox.showerror(
                "Login Failed", "Invalid username or password.")
            return

        # Attempt authentication
        try:
            self.status_label.config(text="🔄 Authenticating...")
            self.update()

            user = self.data_manager.authenticate_admin(username, password)

            if user:
                self.status_label.config(
                    text="✓ Login successful!", fg="#4caf50")
                self.update()
                messagebox.showinfo(
                    "Success", f"Welcome back, {user['full_name'] or user['username']}!")

                if self.remember_var.get():
                    self._save_remembered(username)
                else:
                    self._clear_remembered()

                self.success_callback(user)
                self.destroy()
            else:
                # amazonq-ignore-next-line
                self.login_attempts += 1
                remaining = self.max_attempts - self.login_attempts

                if remaining <= 0:
                    self.status_label.config(
                        text="✗ Too many attempts. Account locked.", fg="#ff6b6b")
                    messagebox.showerror(
                        "Login Failed",
                        f"Too many failed login attempts. Please try again later."
                    )
                    self.destroy()
                else:
                    self.status_label.config(
                        text=f"✗ Invalid credentials ({remaining} attempts left)",
                        fg="#ff6b6b"
                    )
                    messagebox.showerror(
                        "Login Failed",
                        f"Invalid username or password.\n\nAttempts remaining: {remaining}/{self.max_attempts}"
                    )
                    self.password_var.set("")

        except Exception as e:
            self.status_label.config(text="✗ Connection error", fg="#ff6b6b")
            messagebox.showerror(
                "Connection Error",
                f"Failed to connect to database:\n{str(e)}"
            )

    def _load_remembered(self):
        """Prefill username if remember-me was set previously."""
        try:
            if os.path.exists(self.remember_file):
                with open(self.remember_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if data.get("remember") and data.get("username"):
                    self.username_var.set(data["username"])
                    self.remember_var.set(True)
        except Exception:
            # Ignore corrupt file
            pass

    def _save_remembered(self, username: str):
        """Persist the remembered username so the form can prefill next launch."""
        try:
            os.makedirs(os.path.dirname(self.remember_file), exist_ok=True)
            with open(self.remember_file, "w", encoding="utf-8") as f:
                json.dump({"username": username, "remember": True}, f)
        except Exception:
            pass

    def _clear_remembered(self):
        """Delete the remember-me file when the user opts out."""
        try:
            if os.path.exists(self.remember_file):
                os.remove(self.remember_file)
        except Exception:
            pass
