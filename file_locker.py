"""
File Locker - Main GUI Application
A secure file encryption tool with AES and RSA support.
"""

import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from typing import List
import threading

from encryption_backend import AESEncryption, RSAEncryption
from activity_logger import ActivityLogger


class FileLockerGUI:
    """Main GUI application for file encryption and decryption."""

    def __init__(self, root):
        """
        Initialize the File Locker GUI.

        Args:
            root: Tkinter root window
        """
        self.root = root
        self.root.title("File Locker - Secure Encryption Tool")
        self.root.geometry("900x700")
        self.root.resizable(True, True)

        # Initialize logger
        self.logger = ActivityLogger()

        # Selected files list
        self.selected_files = []

        # RSA encryption instance
        self.rsa_encryptor = RSAEncryption()

        # Configure style
        self.setup_styles()

        # Create GUI components
        self.create_widgets()

    def setup_styles(self):
        """Configure ttk styles for better appearance."""
        style = ttk.Style()
        style.theme_use('clam')

        # Configure colors
        style.configure('TFrame', background='#f0f0f0')
        style.configure('TLabel', background='#f0f0f0', font=('Arial', 10))
        style.configure('Title.TLabel', font=('Arial', 14, 'bold'))
        style.configure('TButton', font=('Arial', 10))
        style.configure('Action.TButton', font=('Arial', 11, 'bold'))

    def create_widgets(self):
        """Create and layout all GUI widgets."""
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(4, weight=1)

        # Title
        title_label = ttk.Label(
            main_frame,
            text="🔒 File Locker - Secure Encryption Tool",
            style='Title.TLabel'
        )
        title_label.grid(row=0, column=0, pady=(0, 10), sticky=tk.W)

        # File selection section
        self.create_file_selection_section(main_frame)

        # Encryption settings section
        self.create_encryption_section(main_frame)

        # Action buttons
        self.create_action_buttons(main_frame)

        # Activity log section
        self.create_activity_log_section(main_frame)

        # Status bar
        self.create_status_bar(main_frame)

    def create_file_selection_section(self, parent):
        """Create file selection section."""
        file_frame = ttk.LabelFrame(parent, text="File Selection", padding="10")
        file_frame.grid(row=1, column=0, pady=5, sticky=(tk.W, tk.E, tk.N, tk.S))
        file_frame.columnconfigure(0, weight=1)

        # File list
        self.file_listbox = tk.Listbox(file_frame, height=6, selectmode=tk.EXTENDED)
        self.file_listbox.grid(row=0, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 5))

        # Scrollbar for file list
        scrollbar = ttk.Scrollbar(file_frame, orient=tk.VERTICAL, command=self.file_listbox.yview)
        scrollbar.grid(row=0, column=3, sticky=(tk.N, tk.S), pady=(0, 5))
        self.file_listbox.configure(yscrollcommand=scrollbar.set)

        # Buttons
        ttk.Button(file_frame, text="Add Files", command=self.add_files).grid(
            row=1, column=0, padx=(0, 5), sticky=tk.W
        )
        ttk.Button(file_frame, text="Add Folder", command=self.add_folder).grid(
            row=1, column=1, padx=5, sticky=tk.W
        )
        ttk.Button(file_frame, text="Remove Selected", command=self.remove_files).grid(
            row=1, column=2, padx=5, sticky=tk.W
        )
        ttk.Button(file_frame, text="Clear All", command=self.clear_files).grid(
            row=1, column=3, sticky=tk.W
        )

    def create_encryption_section(self, parent):
        """Create encryption settings section."""
        settings_frame = ttk.LabelFrame(parent, text="Encryption Settings", padding="10")
        settings_frame.grid(row=2, column=0, pady=5, sticky=(tk.W, tk.E))

        # Algorithm selection
        ttk.Label(settings_frame, text="Algorithm:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        self.algorithm_var = tk.StringVar(value="AES")
        algorithm_combo = ttk.Combobox(
            settings_frame,
            textvariable=self.algorithm_var,
            values=["AES", "RSA"],
            state="readonly",
            width=15
        )
        algorithm_combo.grid(row=0, column=1, sticky=tk.W, padx=(0, 20))
        algorithm_combo.bind("<<ComboboxSelected>>", self.on_algorithm_change)

        # Password entry
        ttk.Label(settings_frame, text="Password:").grid(row=0, column=2, sticky=tk.W, padx=(0, 5))
        self.password_var = tk.StringVar()
        self.password_entry = ttk.Entry(settings_frame, textvariable=self.password_var, show="*", width=20)
        self.password_entry.grid(row=0, column=3, sticky=tk.W, padx=(0, 10))

        # Show password checkbox
        self.show_password_var = tk.BooleanVar()
        show_password_check = ttk.Checkbutton(
            settings_frame,
            text="Show",
            variable=self.show_password_var,
            command=self.toggle_password_visibility
        )
        show_password_check.grid(row=0, column=4, sticky=tk.W)

        # Output directory
        ttk.Label(settings_frame, text="Output Directory:").grid(row=1, column=0, sticky=tk.W, pady=(10, 0))
        self.output_dir_var = tk.StringVar(value=os.path.expanduser("~"))
        output_entry = ttk.Entry(settings_frame, textvariable=self.output_dir_var, width=40)
        output_entry.grid(row=1, column=1, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 0), padx=(0, 5))
        ttk.Button(settings_frame, text="Browse", command=self.browse_output_dir).grid(
            row=1, column=4, pady=(10, 0), sticky=tk.W
        )

        # RSA key management (hidden by default)
        self.rsa_frame = ttk.Frame(settings_frame)
        self.rsa_frame.grid(row=2, column=0, columnspan=5, sticky=(tk.W, tk.E), pady=(10, 0))

        ttk.Button(self.rsa_frame, text="Generate RSA Keys", command=self.generate_rsa_keys).grid(
            row=0, column=0, padx=(0, 5), sticky=tk.W
        )
        ttk.Button(self.rsa_frame, text="Load Private Key", command=self.load_private_key).grid(
            row=0, column=1, padx=5, sticky=tk.W
        )
        ttk.Button(self.rsa_frame, text="Load Public Key", command=self.load_public_key).grid(
            row=0, column=2, padx=5, sticky=tk.W
        )

        self.rsa_frame.grid_remove()  # Hide by default

    def create_action_buttons(self, parent):
        """Create action buttons for encryption/decryption."""
        action_frame = ttk.Frame(parent, padding="10")
        action_frame.grid(row=3, column=0, pady=10, sticky=(tk.W, tk.E))

        ttk.Button(
            action_frame,
            text="🔒 Encrypt Files",
            command=self.encrypt_files,
            style='Action.TButton'
        ).grid(row=0, column=0, padx=(0, 10), ipadx=20, ipady=5)

        ttk.Button(
            action_frame,
            text="🔓 Decrypt Files",
            command=self.decrypt_files,
            style='Action.TButton'
        ).grid(row=0, column=1, padx=10, ipadx=20, ipady=5)

        ttk.Button(
            action_frame,
            text="View Activity Log",
            command=self.show_full_activity_log
        ).grid(row=0, column=2, padx=10)

        ttk.Button(
            action_frame,
            text="Export Log",
            command=self.export_log
        ).grid(row=0, column=3, padx=10)

    def create_activity_log_section(self, parent):
        """Create activity log display section."""
        log_frame = ttk.LabelFrame(parent, text="Recent Activity", padding="10")
        log_frame.grid(row=4, column=0, pady=5, sticky=(tk.W, tk.E, tk.N, tk.S))
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)

        self.log_display = scrolledtext.ScrolledText(log_frame, height=8, wrap=tk.WORD, state='disabled')
        self.log_display.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Refresh log button
        ttk.Button(log_frame, text="Refresh", command=self.update_activity_display).grid(
            row=1, column=0, pady=(5, 0), sticky=tk.W
        )

        # Initial log update
        self.update_activity_display()

    def create_status_bar(self, parent):
        """Create status bar."""
        self.status_var = tk.StringVar(value="Ready")
        status_bar = ttk.Label(parent, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.grid(row=5, column=0, sticky=(tk.W, tk.E), pady=(5, 0))

    def add_files(self):
        """Add files to the selection list."""
        files = filedialog.askopenfilenames(title="Select Files to Encrypt/Decrypt")
        for file in files:
            if file not in self.selected_files:
                self.selected_files.append(file)
                self.file_listbox.insert(tk.END, os.path.basename(file))

        self.update_status(f"Added {len(files)} file(s)")

    def add_folder(self):
        """Add all files from a folder to the selection list."""
        folder = filedialog.askdirectory(title="Select Folder")
        if folder:
            count = 0
            for root, dirs, files in os.walk(folder):
                for file in files:
                    file_path = os.path.join(root, file)
                    if file_path not in self.selected_files:
                        self.selected_files.append(file_path)
                        self.file_listbox.insert(tk.END, os.path.basename(file_path))
                        count += 1

            self.update_status(f"Added {count} file(s) from folder")

    def remove_files(self):
        """Remove selected files from the list."""
        selection = self.file_listbox.curselection()
        for index in reversed(selection):
            self.file_listbox.delete(index)
            del self.selected_files[index]

        self.update_status(f"Removed {len(selection)} file(s)")

    def clear_files(self):
        """Clear all files from the selection list."""
        count = len(self.selected_files)
        self.file_listbox.delete(0, tk.END)
        self.selected_files.clear()
        self.update_status(f"Cleared {count} file(s)")

    def browse_output_dir(self):
        """Browse for output directory."""
        directory = filedialog.askdirectory(title="Select Output Directory")
        if directory:
            self.output_dir_var.set(directory)

    def toggle_password_visibility(self):
        """Toggle password visibility."""
        if self.show_password_var.get():
            self.password_entry.configure(show="")
        else:
            self.password_entry.configure(show="*")

    def on_algorithm_change(self, event=None):
        """Handle algorithm selection change."""
        if self.algorithm_var.get() == "RSA":
            self.rsa_frame.grid()
        else:
            self.rsa_frame.grid_remove()

    def generate_rsa_keys(self):
        """Generate RSA key pair."""
        password = self.password_var.get()

        if not password:
            messagebox.showwarning("Warning", "Please enter a password to protect the private key")
            return

        try:
            # Generate keys
            self.rsa_encryptor.generate_keys()

            # Ask where to save keys
            private_key_path = filedialog.asksaveasfilename(
                title="Save Private Key",
                defaultextension=".pem",
                filetypes=[("PEM files", "*.pem"), ("All files", "*.*")]
            )

            if not private_key_path:
                return

            public_key_path = filedialog.asksaveasfilename(
                title="Save Public Key",
                defaultextension=".pem",
                filetypes=[("PEM files", "*.pem"), ("All files", "*.*")]
            )

            if not public_key_path:
                return

            # Save keys
            self.rsa_encryptor.save_keys(private_key_path, public_key_path, password)

            messagebox.showinfo("Success", "RSA keys generated and saved successfully!")
            self.update_status("RSA keys generated")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate RSA keys: {e}")

    def load_private_key(self):
        """Load RSA private key."""
        key_file = filedialog.askopenfilename(
            title="Select Private Key File",
            filetypes=[("PEM files", "*.pem"), ("All files", "*.*")]
        )

        if not key_file:
            return

        password = self.password_var.get()

        try:
            self.rsa_encryptor.load_keys(key_file, password if password else None)
            messagebox.showinfo("Success", "Private key loaded successfully!")
            self.update_status("Private key loaded")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load private key: {e}")

    def load_public_key(self):
        """Load RSA public key."""
        key_file = filedialog.askopenfilename(
            title="Select Public Key File",
            filetypes=[("PEM files", "*.pem"), ("All files", "*.*")]
        )

        if not key_file:
            return

        try:
            self.rsa_encryptor.load_public_key(key_file)
            messagebox.showinfo("Success", "Public key loaded successfully!")
            self.update_status("Public key loaded")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load public key: {e}")

    def encrypt_files(self):
        """Encrypt selected files."""
        if not self.selected_files:
            messagebox.showwarning("Warning", "Please select files to encrypt")
            return

        password = self.password_var.get()
        algorithm = self.algorithm_var.get()

        if algorithm == "AES" and not password:
            messagebox.showwarning("Warning", "Please enter a password for AES encryption")
            return

        if algorithm == "RSA" and not self.rsa_encryptor.public_key:
            messagebox.showwarning("Warning", "Please load or generate RSA keys first")
            return

        output_dir = self.output_dir_var.get()
        if not os.path.exists(output_dir):
            messagebox.showerror("Error", "Output directory does not exist")
            return

        # Run encryption in a separate thread to prevent GUI freezing
        thread = threading.Thread(target=self._encrypt_files_thread, args=(algorithm, password, output_dir))
        thread.daemon = True
        thread.start()

    def _encrypt_files_thread(self, algorithm, password, output_dir):
        """Thread function for file encryption."""
        success_count = 0
        fail_count = 0

        for file_path in self.selected_files:
            try:
                file_name = os.path.basename(file_path)
                output_file = os.path.join(output_dir, f"{file_name}.encrypted")

                if algorithm == "AES":
                    encryptor = AESEncryption(password)
                    success = encryptor.encrypt_file(file_path, output_file)
                else:  # RSA
                    success = self.rsa_encryptor.encrypt_file(file_path, output_file)

                if success:
                    success_count += 1
                    self.logger.log_activity(
                        "encrypt", file_path, algorithm, "success",
                        f"Encrypted to {output_file}"
                    )
                else:
                    fail_count += 1
                    self.logger.log_activity(
                        "encrypt", file_path, algorithm, "failed",
                        "Encryption failed"
                    )

            except Exception as e:
                fail_count += 1
                self.logger.log_activity(
                    "encrypt", file_path, algorithm, "failed", str(e)
                )

        # Update GUI from main thread
        self.root.after(0, lambda: self._encryption_complete(success_count, fail_count))

    def _encryption_complete(self, success_count, fail_count):
        """Handle encryption completion."""
        messagebox.showinfo(
            "Encryption Complete",
            f"Successfully encrypted: {success_count}\nFailed: {fail_count}"
        )
        self.update_status(f"Encrypted {success_count} file(s)")
        self.update_activity_display()

    def decrypt_files(self):
        """Decrypt selected files."""
        if not self.selected_files:
            messagebox.showwarning("Warning", "Please select files to decrypt")
            return

        password = self.password_var.get()
        algorithm = self.algorithm_var.get()

        if algorithm == "AES" and not password:
            messagebox.showwarning("Warning", "Please enter the password for AES decryption")
            return

        if algorithm == "RSA" and not self.rsa_encryptor.private_key:
            messagebox.showwarning("Warning", "Please load the private key for RSA decryption")
            return

        output_dir = self.output_dir_var.get()
        if not os.path.exists(output_dir):
            messagebox.showerror("Error", "Output directory does not exist")
            return

        # Run decryption in a separate thread
        thread = threading.Thread(target=self._decrypt_files_thread, args=(algorithm, password, output_dir))
        thread.daemon = True
        thread.start()

    def _decrypt_files_thread(self, algorithm, password, output_dir):
        """Thread function for file decryption."""
        success_count = 0
        fail_count = 0

        for file_path in self.selected_files:
            try:
                file_name = os.path.basename(file_path)

                # Remove .encrypted extension if present
                if file_name.endswith('.encrypted'):
                    output_name = file_name[:-10]  # Remove '.encrypted'
                else:
                    output_name = f"{file_name}.decrypted"

                output_file = os.path.join(output_dir, output_name)

                if algorithm == "AES":
                    decryptor = AESEncryption(password)
                    success = decryptor.decrypt_file(file_path, output_file)
                else:  # RSA
                    success = self.rsa_encryptor.decrypt_file(file_path, output_file)

                if success:
                    success_count += 1
                    self.logger.log_activity(
                        "decrypt", file_path, algorithm, "success",
                        f"Decrypted to {output_file}"
                    )
                else:
                    fail_count += 1
                    self.logger.log_activity(
                        "decrypt", file_path, algorithm, "failed",
                        "Decryption failed - wrong password or corrupted file"
                    )

            except Exception as e:
                fail_count += 1
                self.logger.log_activity(
                    "decrypt", file_path, algorithm, "failed", str(e)
                )

        # Update GUI from main thread
        self.root.after(0, lambda: self._decryption_complete(success_count, fail_count))

    def _decryption_complete(self, success_count, fail_count):
        """Handle decryption completion."""
        messagebox.showinfo(
            "Decryption Complete",
            f"Successfully decrypted: {success_count}\nFailed: {fail_count}"
        )
        self.update_status(f"Decrypted {success_count} file(s)")
        self.update_activity_display()

    def update_activity_display(self):
        """Update the activity log display."""
        recent_logs = self.logger.get_recent_logs(10)

        self.log_display.configure(state='normal')
        self.log_display.delete(1.0, tk.END)

        if not recent_logs:
            self.log_display.insert(tk.END, "No activity logged yet.\n")
        else:
            for log in reversed(recent_logs):
                timestamp = log.get('timestamp', '')[:19]  # Remove milliseconds
                operation = log.get('operation', '').upper()
                file_name = log.get('file', '')
                algorithm = log.get('algorithm', '')
                status = log.get('status', '')

                status_symbol = "✓" if status == "success" else "✗"
                log_line = f"{status_symbol} [{timestamp}] {operation} - {file_name} ({algorithm}) - {status}\n"
                self.log_display.insert(tk.END, log_line)

        self.log_display.configure(state='disabled')

    def show_full_activity_log(self):
        """Show full activity log in a new window."""
        log_window = tk.Toplevel(self.root)
        log_window.title("Full Activity Log")
        log_window.geometry("800x600")

        # Create text widget with scrollbar
        text_frame = ttk.Frame(log_window, padding="10")
        text_frame.pack(fill=tk.BOTH, expand=True)

        log_text = scrolledtext.ScrolledText(text_frame, wrap=tk.WORD)
        log_text.pack(fill=tk.BOTH, expand=True)

        # Get all logs
        all_logs = self.logger.read_logs()

        if not all_logs:
            log_text.insert(tk.END, "No activity logged yet.\n")
        else:
            # Display statistics
            stats = self.logger.get_statistics()
            log_text.insert(tk.END, "=== Activity Statistics ===\n")
            log_text.insert(tk.END, f"Total Operations: {stats['total_operations']}\n")
            log_text.insert(tk.END, f"Encryptions: {stats['encryptions']}\n")
            log_text.insert(tk.END, f"Decryptions: {stats['decryptions']}\n")
            log_text.insert(tk.END, f"Successful: {stats['successful']}\n")
            log_text.insert(tk.END, f"Failed: {stats['failed']}\n")
            log_text.insert(tk.END, f"AES Operations: {stats['aes_operations']}\n")
            log_text.insert(tk.END, f"RSA Operations: {stats['rsa_operations']}\n")
            log_text.insert(tk.END, "\n=== Activity Log ===\n\n")

            # Display all logs
            for log in reversed(all_logs):
                log_text.insert(tk.END, f"Timestamp: {log.get('timestamp', '')}\n")
                log_text.insert(tk.END, f"Operation: {log.get('operation', '').upper()}\n")
                log_text.insert(tk.END, f"File: {log.get('file', '')}\n")
                log_text.insert(tk.END, f"Path: {log.get('full_path', '')}\n")
                log_text.insert(tk.END, f"Algorithm: {log.get('algorithm', '')}\n")
                log_text.insert(tk.END, f"Status: {log.get('status', '')}\n")
                log_text.insert(tk.END, f"Details: {log.get('details', '')}\n")
                log_text.insert(tk.END, "-" * 80 + "\n\n")

        log_text.configure(state='disabled')

    def export_log(self):
        """Export activity log to a file."""
        export_file = filedialog.asksaveasfilename(
            title="Export Activity Log",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("Text files", "*.txt"), ("All files", "*.*")]
        )

        if export_file:
            try:
                self.logger.export_logs(export_file)
                messagebox.showinfo("Success", f"Activity log exported to:\n{export_file}")
                self.update_status("Log exported successfully")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export log: {e}")

    def update_status(self, message):
        """Update status bar message."""
        self.status_var.set(message)


def main():
    """Main entry point for the application."""
    root = tk.Tk()
    app = FileLockerGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
