"""
Activity Logger Module
Tracks all encryption and decryption operations with timestamps.
"""

import os
import json
from datetime import datetime
from typing import Dict, List


class ActivityLogger:
    """Manages activity logging for file encryption/decryption operations."""

    def __init__(self, log_file: str = "encryption_activity.log"):
        """
        Initialize the activity logger.

        Args:
            log_file: Path to the log file
        """
        self.log_file = log_file
        self._ensure_log_file_exists()

    def _ensure_log_file_exists(self):
        """Create log file if it doesn't exist."""
        if not os.path.exists(self.log_file):
            with open(self.log_file, 'w') as f:
                json.dump([], f)

    def log_activity(self, operation: str, file_path: str,
                    algorithm: str, status: str, details: str = ""):
        """
        Log an encryption or decryption activity.

        Args:
            operation: Type of operation (encrypt/decrypt)
            file_path: Path to the file being processed
            algorithm: Encryption algorithm used (AES/RSA)
            status: Operation status (success/failed)
            details: Additional details or error messages
        """
        try:
            # Read existing logs
            logs = self.read_logs()

            # Create new log entry
            log_entry = {
                "timestamp": datetime.now().isoformat(),
                "operation": operation,
                "file": os.path.basename(file_path),
                "full_path": file_path,
                "algorithm": algorithm,
                "status": status,
                "details": details
            }

            # Append new entry
            logs.append(log_entry)

            # Write back to file
            with open(self.log_file, 'w') as f:
                json.dump(logs, f, indent=2)

        except Exception as e:
            print(f"Logging error: {e}")

    def read_logs(self) -> List[Dict]:
        """
        Read all log entries.

        Returns:
            List of log entries as dictionaries
        """
        try:
            with open(self.log_file, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return []

    def get_recent_logs(self, count: int = 10) -> List[Dict]:
        """
        Get the most recent log entries.

        Args:
            count: Number of recent entries to retrieve

        Returns:
            List of recent log entries
        """
        logs = self.read_logs()
        return logs[-count:] if logs else []

    def filter_logs(self, operation: str = None, status: str = None,
                   algorithm: str = None) -> List[Dict]:
        """
        Filter logs by specific criteria.

        Args:
            operation: Filter by operation type (encrypt/decrypt)
            status: Filter by status (success/failed)
            algorithm: Filter by algorithm (AES/RSA)

        Returns:
            Filtered list of log entries
        """
        logs = self.read_logs()
        filtered = logs

        if operation:
            filtered = [log for log in filtered if log.get("operation") == operation]
        if status:
            filtered = [log for log in filtered if log.get("status") == status]
        if algorithm:
            filtered = [log for log in filtered if log.get("algorithm") == algorithm]

        return filtered

    def clear_logs(self):
        """Clear all log entries."""
        with open(self.log_file, 'w') as f:
            json.dump([], f)

    def export_logs(self, export_file: str):
        """
        Export logs to a different file.

        Args:
            export_file: Path to export the logs
        """
        logs = self.read_logs()
        with open(export_file, 'w') as f:
            json.dump(logs, f, indent=2)

    def get_statistics(self) -> Dict:
        """
        Get statistics about encryption activities.

        Returns:
            Dictionary containing activity statistics
        """
        logs = self.read_logs()

        stats = {
            "total_operations": len(logs),
            "encryptions": len([log for log in logs if log.get("operation") == "encrypt"]),
            "decryptions": len([log for log in logs if log.get("operation") == "decrypt"]),
            "successful": len([log for log in logs if log.get("status") == "success"]),
            "failed": len([log for log in logs if log.get("status") == "failed"]),
            "aes_operations": len([log for log in logs if log.get("algorithm") == "AES"]),
            "rsa_operations": len([log for log in logs if log.get("algorithm") == "RSA"])
        }

        return stats
