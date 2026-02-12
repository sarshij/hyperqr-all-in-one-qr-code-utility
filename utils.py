"""
Utility functions for QR Code Scanner
Provides helper functions for type detection, validation, file operations, and Windows admin checks
"""

import re
import json
import csv
import os
import sys
import ctypes
from datetime import datetime
from typing import Dict, List, Optional
import pyperclip
import webbrowser


class QRTypeDetector:
    """Detects and classifies QR code content types"""
    
    @staticmethod
    def detect_type(data: str) -> str:
        """
        Detect the type of QR code content
        
        Args:
            data: The decoded QR code string
            
        Returns:
            String indicating the type: 'wifi', 'url', 'email', 'tel', 'sms', 'vcard', 'text'
        """
        if not data:
            return 'empty'
        
        data_upper = data.upper()
        
        # WiFi QR Code
        if data_upper.startswith('WIFI:'):
            return 'wifi'
        
        # URL
        if re.match(r'^https?://', data, re.IGNORECASE) or re.match(r'^www\.', data, re.IGNORECASE):
            return 'url'
        
        # Email
        if data.startswith('mailto:') or re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', data):
            return 'email'
        
        # Phone
        if data.startswith('tel:') or re.match(r'^\+?[\d\s\-\(\)]{10,}$', data):
            return 'tel'
        
        # SMS
        if data_upper.startswith('SMSTO:') or data_upper.startswith('SMS:'):
            return 'sms'
        
        # vCard
        if data_upper.startswith('BEGIN:VCARD'):
            return 'vcard'
        
        # Geo location
        if data_upper.startswith('GEO:'):
            return 'geo'
        
        # Calendar event
        if data_upper.startswith('BEGIN:VEVENT'):
            return 'event'
        
        # Default to text
        return 'text'
    
    @staticmethod
    def get_type_icon(qr_type: str) -> str:
        """Get an icon/emoji for the QR type"""
        icons = {
            'wifi': '📶',
            'url': '🔗',
            'email': '📧',
            'tel': '📞',
            'sms': '💬',
            'vcard': '👤',
            'geo': '📍',
            'event': '📅',
            'text': '📄',
            'empty': '❌'
        }
        return icons.get(qr_type, '📄')


class DataValidator:
    """Validates various data formats"""
    
    @staticmethod
    def is_valid_url(url: str) -> bool:
        """Check if string is a valid URL"""
        url_pattern = re.compile(
            r'^https?://'  # http:// or https://
            r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain...
            r'localhost|'  # localhost...
            r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
            r'(?::\d+)?'  # optional port
            r'(?:/?|[/?]\S+)$', re.IGNORECASE)
        return url_pattern.match(url) is not None
    
    @staticmethod
    def is_valid_email(email: str) -> bool:
        """Check if string is a valid email"""
        email_pattern = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
        return email_pattern.match(email) is not None


class ClipboardManager:
    """Manages clipboard operations"""
    
    @staticmethod
    def copy_to_clipboard(text: str) -> bool:
        """
        Copy text to clipboard
        
        Args:
            text: Text to copy
            
        Returns:
            True if successful, False otherwise
        """
        try:
            pyperclip.copy(text)
            return True
        except Exception as e:
            print(f"Error copying to clipboard: {e}")
            return False


class FileManager:
    """Handles file operations for scan history"""
    
    HISTORY_FILE = "scan_history.json"
    
    @staticmethod
    def save_scan(data: str, qr_type: str) -> bool:
        """
        Save a scan to history
        
        Args:
            data: The scanned data
            qr_type: The type of QR code
            
        Returns:
            True if successful, False otherwise
        """
        try:
            history = FileManager.load_history()
            
            scan_entry = {
                'timestamp': datetime.now().isoformat(),
                'data': data,
                'type': qr_type
            }
            
            history.append(scan_entry)
            
            with open(FileManager.HISTORY_FILE, 'w', encoding='utf-8') as f:
                json.dump(history, f, indent=2, ensure_ascii=False)
            
            return True
        except Exception as e:
            print(f"Error saving scan: {e}")
            return False
    
    @staticmethod
    def load_history() -> List[Dict]:
        """
        Load scan history from file
        
        Returns:
            List of scan entries
        """
        if not os.path.exists(FileManager.HISTORY_FILE):
            return []
        
        try:
            with open(FileManager.HISTORY_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading history: {e}")
            return []
    
    @staticmethod
    def export_to_csv(filename: str) -> bool:
        """
        Export history to CSV file
        
        Args:
            filename: Output CSV filename
            
        Returns:
            True if successful, False otherwise
        """
        try:
            history = FileManager.load_history()
            
            if not history:
                return False
            
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=['timestamp', 'type', 'data'])
                writer.writeheader()
                writer.writerows(history)
            
            return True
        except Exception as e:
            print(f"Error exporting to CSV: {e}")
            return False
    
    @staticmethod
    def clear_history() -> bool:
        """Clear all scan history"""
        try:
            if os.path.exists(FileManager.HISTORY_FILE):
                os.remove(FileManager.HISTORY_FILE)
            return True
        except Exception as e:
            print(f"Error clearing history: {e}")
            return False


class SystemUtils:
    """System-level utilities"""
    
    @staticmethod
    def is_admin() -> bool:
        """
        Check if the script is running with administrator privileges
        
        Returns:
            True if running as admin, False otherwise
        """
        try:
            return ctypes.windll.shell32.IsUserAnAdmin()
        except:
            return False
    
    @staticmethod
    def run_as_admin():
        """Restart the script with administrator privileges"""
        try:
            if sys.platform == 'win32':
                ctypes.windll.shell32.ShellExecuteW(
                    None, "runas", sys.executable, " ".join(sys.argv), None, 1
                )
        except Exception as e:
            print(f"Error requesting admin privileges: {e}")
    
    @staticmethod
    def open_url(url: str) -> bool:
        """
        Open URL in default browser
        
        Args:
            url: URL to open
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Add http:// if not present
            if not url.startswith(('http://', 'https://')):
                url = 'http://' + url
            
            webbrowser.open(url)
            return True
        except Exception as e:
            print(f"Error opening URL: {e}")
            return False


def format_timestamp(iso_timestamp: str) -> str:
    """
    Format ISO timestamp to readable string
    
    Args:
        iso_timestamp: ISO format timestamp string
        
    Returns:
        Formatted timestamp string
    """
    try:
        dt = datetime.fromisoformat(iso_timestamp)
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    except:
        return iso_timestamp


def truncate_text(text: str, max_length: int = 50) -> str:
    """
    Truncate text to max length with ellipsis
    
    Args:
        text: Text to truncate
        max_length: Maximum length
        
    Returns:
        Truncated text
    """
    if len(text) <= max_length:
        return text
    return text[:max_length-3] + "..."
