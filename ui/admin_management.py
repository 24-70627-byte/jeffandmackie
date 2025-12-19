"""Admin management panel for creating, editing, and removing administrator accounts."""

import tkinter as tk
from tkinter import ttk, messagebox
from database.interfaces import IDataManager
from utils.auth import hash_password, validate_username, validate_email, validate_password_strength
from config.settings import THEME_CONFIG


class AdminManagement(tk.Frame):
    """Admin management interface - allows logged-in admins to add other admins."""

    def __init__(self, parent, data_manager: IDataManager, current_user: dict):
        super().__init__(parent)
        self.data_manager = data_manager
        self.current_user = current_user

        self.configure(bg=THEME_CONFIG["bg_primary"])
        self._build_ui()

    def _build_ui(self):
        """Lay out the admin creation form and the admin list table."""
        # Header
        header = tk.Label(
            self, text="👥 Admin Management", fg=THEME_CONFIG["accent"], bg=THEME_CONFIG["bg_primary"],
            font=("Segoe UI", 24, "bold"))
        header.pack(pady=20)

        # Current user info
        info = tk.Label(
            self, text=f"Logged in as: {self.current_user['username']} ({self.current_user['full_name'] or 'No name'})",
            fg=THEME_CONFIG["text_primary"], bg=THEME_CONFIG["bg_primary"], font=("Segoe UI", 10))
        info.pack()

        # Separator
        ttk.Separator(self, orient='horizontal').pack(fill=tk.X, pady=10)

        # Add Admin Section
        add_frame = tk.LabelFrame(
            self, text="Add New Admin", fg=THEME_CONFIG["accent"], bg=THEME_CONFIG["bg_secondary"],
            font=("Segoe UI", 12, "bold"), padx=15, pady=10)
        add_frame.pack(fill=tk.X, padx=20, pady=5)

        # Create two columns for form fields
        left_column = tk.Frame(add_frame, bg=THEME_CONFIG["bg_secondary"])
        left_column.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        right_column = tk.Frame(add_frame, bg=THEME_CONFIG["bg_secondary"])
        right_column.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        # Left column fields
        tk.Label(left_column, text="Username:", fg=THEME_CONFIG["text_primary"], bg=THEME_CONFIG["bg_secondary"],
                 font=("Segoe UI", 9)).pack(anchor="w", pady=(3, 2))
        self.username_var = tk.StringVar()
        tk.Entry(left_column, textvariable=self.username_var,
                 width=20).pack(anchor="w", pady=2)

        tk.Label(left_column, text="Email:", fg=THEME_CONFIG["text_primary"], bg=THEME_CONFIG["bg_secondary"],
                 font=("Segoe UI", 9)).pack(anchor="w", pady=(5, 2))
        self.email_var = tk.StringVar()
        tk.Entry(left_column, textvariable=self.email_var,
                 width=20).pack(anchor="w", pady=2)

        tk.Label(left_column, text="Password:", fg=THEME_CONFIG["text_primary"], bg=THEME_CONFIG["bg_secondary"],
                 font=("Segoe UI", 9)).pack(anchor="w", pady=(5, 2))
        self.password_var = tk.StringVar()
        tk.Entry(left_column, textvariable=self.password_var,
                 show="*", width=20).pack(anchor="w", pady=2)

        # Right column fields
        tk.Label(right_column, text="Full Name:", fg=THEME_CONFIG["text_primary"], bg=THEME_CONFIG["bg_secondary"],
                 font=("Segoe UI", 9)).pack(anchor="w", pady=(3, 2))
        self.fullname_var = tk.StringVar()
        tk.Entry(right_column, textvariable=self.fullname_var,
                 width=20).pack(anchor="w", pady=2)

        tk.Label(right_column, text="Confirm Password:", fg=THEME_CONFIG["text_primary"], bg=THEME_CONFIG["bg_secondary"],
                 font=("Segoe UI", 9)).pack(anchor="w", pady=(5, 2))
        self.confirm_var = tk.StringVar()
        tk.Entry(right_column, textvariable=self.confirm_var,
                 show="*", width=20).pack(anchor="w", pady=2)

        # Button row
        button_row = tk.Frame(add_frame, bg=THEME_CONFIG["bg_secondary"])
        button_row.pack(fill=tk.X, pady=(10, 0))

        ttk.Button(button_row, text="Create Admin",
                   command=self.create_admin).pack(side=tk.LEFT, padx=2)

        # Admin list section
        list_frame = tk.LabelFrame(
            self, text="Current Admins", fg=THEME_CONFIG["accent"], bg=THEME_CONFIG["bg_secondary"],
            font=("Segoe UI", 12, "bold"), padx=10, pady=10)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=5)

        # Treeview for admins
        self.tree = ttk.Treeview(list_frame, height=6, columns=(
            "Username", "Email", "Full Name", "Created"), show="headings")
        self.tree.column("Username", width=100)
        self.tree.column("Email", width=150)
        self.tree.column("Full Name", width=120)
        self.tree.column("Created", width=120)

        self.tree.heading("Username", text="Username")
        self.tree.heading("Email", text="Email")
        self.tree.heading("Full Name", text="Full Name")
        self.tree.heading("Created", text="Created At")

        self.tree.pack(fill=tk.BOTH, expand=True)

        # Button frame
        button_frame = tk.Frame(list_frame, bg=THEME_CONFIG["bg_secondary"])
        button_frame.pack(fill=tk.X, pady=10)

        # Refresh button
        refresh_btn = tk.Button(
            button_frame, text="🔄 Refresh List",
            command=self.refresh_admin_list,
            bg=THEME_CONFIG["accent"], fg="white", font=(
                "Segoe UI", 10, "bold"),
            padx=10, pady=5, relief=tk.RAISED, cursor="hand2")
        refresh_btn.pack(side=tk.LEFT, padx=5)

        # Edit button
        edit_btn = tk.Button(
            button_frame, text="✏️ Edit Selected",
            command=self.edit_selected_admin,
            bg=THEME_CONFIG["warning"], fg="white", font=(
                "Segoe UI", 10, "bold"),
            padx=10, pady=5, relief=tk.RAISED, cursor="hand2")
        edit_btn.pack(side=tk.LEFT, padx=5)

        # Delete button
        delete_btn = tk.Button(
            button_frame, text="🗑️ Delete Selected",
            command=self.delete_selected_admin,
            bg=THEME_CONFIG["danger"], fg="white", font=("Segoe UI", 10, "bold"),
            padx=10, pady=5, relief=tk.RAISED, cursor="hand2")
        delete_btn.pack(side=tk.LEFT, padx=5)

        # Load initial data
        self.refresh_admin_list()

    def create_admin(self):
        """Validate form inputs and register a new admin account."""
        username = self.username_var.get().strip()
        email = self.email_var.get().strip()
        fullname = self.fullname_var.get().strip()
        password = self.password_var.get().strip()
        confirm = self.confirm_var.get().strip()

        warnings = []

        # Validate username
        user_errors = validate_username(username)
        if user_errors:
            warnings.extend(user_errors)

        # Validate email
        email_errors = validate_email(email)
        if email_errors:
            warnings.extend(email_errors)

        # Validate password strength
        if not password:
            warnings.append("Password cannot be empty.")
        elif len(password) < 8:
            warnings.append("Password must be at least 8 characters long.")

        # Password confirmation
        if password != confirm:
            warnings.append("Passwords do not match.")

        # Show warnings if any
        if warnings:
            messagebox.showwarning("Validation Error", "\n".join(warnings))
            return

        # Register new admin
        success = self.data_manager.register_admin(
            username, email, password, fullname, created_by=self.current_user['id']
        )
        if success:
            messagebox.showinfo(
                "✅ Success",
                f"Admin account '{username}' has been created successfully!")
            self.username_var.set("")
            self.email_var.set("")
            self.fullname_var.set("")
            self.password_var.set("")
            self.confirm_var.set("")
            self.refresh_admin_list()
        else:
            messagebox.showerror(
                "❌ Error",
                f"Failed to create admin account '{username}'.\n\n"
                "Please check your input and try again.")

    def refresh_admin_list(self):
        """Refresh the list of admins."""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Fetch admins
        admins = self.data_manager.get_all_admins()
        for admin in admins:
            self.tree.insert("", "end", values=(
                admin['username'],
                admin['email'],
                admin['full_name'] or "-",
                admin['created_at'].strftime(
                    "%Y-%m-%d") if admin['created_at'] else "-"
            ))

    def delete_selected_admin(self):
        """Delete the selected admin account with enhanced safety."""
        # Get selected item
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning(
                "No Selection", "Please select an admin to delete.")
            return

        # Get the selected admin's username
        selected_item = selection[0]
        values = self.tree.item(selected_item)['values']
        username = values[0]

        # Get the admin ID from database
        admins = self.data_manager.get_all_admins()
        selected_admin = None
        for admin in admins:
            if admin['username'] == username:
                selected_admin = admin
                break

        if not selected_admin:
            messagebox.showerror("Error", "Admin not found in database.")
            return

        # Prevent self-deletion
        if selected_admin['id'] == self.current_user['id']:
            messagebox.showerror(
                "⚠️ Cannot Delete Self",
                "You cannot delete your own admin account.\n\n"
                "Please ask another administrator to deactivate your account if needed.")
            return

        # Additional check - prevent deleting the last active admin
        active_admins = [a for a in admins if a.get('is_active', True)]
        if len(active_admins) <= 1:
            messagebox.showerror(
                "⚠️ Cannot Delete Last Admin",
                "You cannot delete the last active administrator account.\n\n"
                "At least one active admin must remain in the system.")
            return

        # Enhanced confirmation dialog
        confirm_msg = (
            f"⚠️ DELETE ADMIN ACCOUNT\n\n"
            f"Username: {username}\n"
            f"Email: {values[1]}\n"
            f"Full Name: {values[2]}\n\n"
            f"This will DEACTIVATE this administrator account.\n\n"
            f"Are you absolutely sure you want to proceed?"
        )

        confirm = messagebox.askyesno(
            "Confirm Admin Deletion",
            confirm_msg
        )
        if not confirm:
            return

        # Delete admin with error handling
        try:
            success = self.data_manager.delete_admin(selected_admin['id'])
            if success:
                messagebox.showinfo(
                    "✅ Success",
                    f"Admin account '{username}' has been successfully deactivated.\n\n"
                    f"This user can no longer access the system.")
                self.refresh_admin_list()
            else:
                messagebox.showerror(
                    "❌ Deletion Failed",
                    f"Failed to delete admin '{username}'.\n\n"
                    "Please try again or contact support.")
        except Exception as e:
            messagebox.showerror(
                "❌ Error",
                f"An error occurred while deleting the admin:\n\n{str(e)}")

    def edit_selected_admin(self):
        """Edit the selected admin account."""
        # Get selected item
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning(
                "No Selection", "Please select an admin to edit.")
            return

        # Get the selected admin's username
        selected_item = selection[0]
        values = self.tree.item(selected_item)['values']
        username = values[0]

        # Get the admin ID from database
        admins = self.data_manager.get_all_admins()
        selected_admin = None
        for admin in admins:
            if admin['username'] == username:
                selected_admin = admin
                break

        if not selected_admin:
            messagebox.showerror("Error", "Admin not found.")
            return

        # Create edit window
        edit_window = tk.Toplevel(self)
        edit_window.title(f"Edit Admin - {username}")
        edit_window.geometry("400x350")
        edit_window.configure(bg=THEME_CONFIG["bg_primary"])
        edit_window.grab_set()

        # Header
        header_label = tk.Label(
            edit_window, text=f"✏️ Edit Admin: {username}",
            fg=THEME_CONFIG["accent"], bg=THEME_CONFIG["bg_primary"], font=("Segoe UI", 14, "bold"))
        header_label.pack(pady=15)

        # Main frame
        main_frame = tk.Frame(edit_window, bg=THEME_CONFIG["bg_primary"])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # Email field
        tk.Label(main_frame, text="Email:", fg=THEME_CONFIG["text_primary"], bg=THEME_CONFIG["bg_primary"],
                 font=("Segoe UI", 10)).pack(anchor="w", pady=(10, 5))
        email_var = tk.StringVar(value=selected_admin['email'])
        email_entry = tk.Entry(main_frame, textvariable=email_var, width=40)
        email_entry.pack(anchor="w", pady=5)

        # Full Name field
        tk.Label(main_frame, text="Full Name:", fg=THEME_CONFIG["text_primary"], bg=THEME_CONFIG["bg_primary"],
                 font=("Segoe UI", 10)).pack(anchor="w", pady=(10, 5))
        fullname_var = tk.StringVar(
            value=selected_admin.get('full_name') or "")
        fullname_entry = tk.Entry(
            main_frame, textvariable=fullname_var, width=40)
        fullname_entry.pack(anchor="w", pady=5)

        # New Password (optional)
        tk.Label(main_frame, text="New Password (leave blank to keep current):", fg=THEME_CONFIG["text_primary"], bg=THEME_CONFIG["bg_primary"],
                 font=("Segoe UI", 10)).pack(anchor="w", pady=(10, 5))
        password_var = tk.StringVar()
        password_entry = tk.Entry(
            main_frame, textvariable=password_var, show="*", width=40)
        password_entry.pack(anchor="w", pady=5)

        # Confirm Password
        tk.Label(main_frame, text="Confirm Password:", fg=THEME_CONFIG["text_primary"], bg=THEME_CONFIG["bg_primary"],
                 font=("Segoe UI", 10)).pack(anchor="w", pady=(10, 5))
        confirm_var = tk.StringVar()
        confirm_entry = tk.Entry(
            main_frame, textvariable=confirm_var, show="*", width=40)
        confirm_entry.pack(anchor="w", pady=5)

        # Button frame
        button_frame = tk.Frame(main_frame, bg=THEME_CONFIG["bg_primary"])
        button_frame.pack(fill=tk.X, pady=15)

        def save_changes():
            """Save the edited admin information."""
            new_email = email_var.get().strip()
            new_fullname = fullname_var.get().strip()
            new_password = password_var.get().strip()
            confirm_password = confirm_var.get().strip()

            # Validate email
            if not new_email:
                messagebox.showwarning(
                    "Validation Error", "Email cannot be empty.")
                return

            email_errors = validate_email(new_email)
            if email_errors:
                messagebox.showwarning(
                    "Validation Error", "\n".join(email_errors))
                return

            # Validate password if provided
            if new_password or confirm_password:
                if new_password != confirm_password:
                    messagebox.showwarning(
                        "Validation Error", "Passwords do not match.")
                    return

                if len(new_password) < 8:
                    messagebox.showwarning(
                        "Validation Error", "Password must be at least 8 characters.")
                    return

                # Update with new password
                success = self.data_manager.update_admin_with_password(
                    selected_admin['id'], new_email, new_fullname, new_password
                )
            else:
                # Update without password change
                success = self.data_manager.update_admin(
                    selected_admin['id'], full_name=new_fullname
                )

            if success:
                messagebox.showinfo(
                    "Success", "Admin information updated successfully.")
                self.refresh_admin_list()
                edit_window.destroy()
            else:
                messagebox.showerror("Error", "Failed to update admin.")

        # Save button
        ttk.Button(button_frame, text="💾 Save Changes",
                   command=save_changes).pack(side=tk.LEFT, padx=5)

        # Cancel button
        ttk.Button(button_frame, text="❌ Cancel",
                   command=edit_window.destroy).pack(side=tk.LEFT, padx=5)
