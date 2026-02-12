"""
WiFi QR Code Handler
Parses WiFi QR codes and connects to WiFi networks on Windows
"""

import re
import subprocess
import os
import tempfile
from typing import Optional, Dict, Tuple


class WiFiHandler:
    """Handles WiFi QR code parsing and connection"""
    
    @staticmethod
    def parse_wifi_qr(data: str) -> Optional[Dict[str, str]]:
        """
        Parse WiFi QR code data
        
        WiFi QR format: WIFI:T:<type>;S:<ssid>;P:<password>;H:<hidden>;;
        
        Args:
            data: QR code data string
            
        Returns:
            Dictionary with WiFi info, or None if invalid
        """
        if not data.upper().startswith('WIFI:'):
            return None
        
        try:
            # Initialize result dictionary
            wifi_info = {
                'ssid': '',
                'password': '',
                'security': 'nopass',
                'hidden': False
            }
            
            # Remove WIFI: prefix
            data = data[5:]
            
            # Parse fields using regex
            # Security type
            type_match = re.search(r'T:([^;]+);', data, re.IGNORECASE)
            if type_match:
                security = type_match.group(1).upper()
                if security in ['WPA', 'WPA2', 'WPA/WPA2']:
                    wifi_info['security'] = 'WPA2PSK'
                elif security == 'WEP':
                    wifi_info['security'] = 'WEP'
                else:
                    wifi_info['security'] = 'open'
            
            # SSID
            ssid_match = re.search(r'S:([^;]+);', data, re.IGNORECASE)
            if ssid_match:
                wifi_info['ssid'] = ssid_match.group(1)
            else:
                return None  # SSID is required
            
            # Password
            password_match = re.search(r'P:([^;]+);', data, re.IGNORECASE)
            if password_match:
                wifi_info['password'] = password_match.group(1)
            
            # Hidden network
            hidden_match = re.search(r'H:(true|false);', data, re.IGNORECASE)
            if hidden_match:
                wifi_info['hidden'] = hidden_match.group(1).lower() == 'true'
            
            return wifi_info
            
        except Exception as e:
            print(f"Error parsing WiFi QR: {e}")
            return None
    
    @staticmethod
    def create_wifi_profile_xml(ssid: str, password: str, security: str = 'WPA2PSK') -> str:
        """
        Create Windows WiFi profile XML
        
        Args:
            ssid: Network SSID
            password: Network password
            security: Security type (WPA2PSK, WEP, open)
            
        Returns:
            XML profile string
        """
        if security == 'open':
            # Open network (no password)
            xml = f"""<?xml version="1.0"?>
<WLANProfile xmlns="http://www.microsoft.com/networking/WLAN/profile/v1">
    <name>{ssid}</name>
    <SSIDConfig>
        <SSID>
            <name>{ssid}</name>
        </SSID>
    </SSIDConfig>
    <connectionType>ESS</connectionType>
    <connectionMode>auto</connectionMode>
    <MSM>
        <security>
            <authEncryption>
                <authentication>open</authentication>
                <encryption>none</encryption>
                <useOneX>false</useOneX>
            </authEncryption>
        </security>
    </MSM>
</WLANProfile>"""
        
        elif security == 'WEP':
            xml = f"""<?xml version="1.0"?>
<WLANProfile xmlns="http://www.microsoft.com/networking/WLAN/profile/v1">
    <name>{ssid}</name>
    <SSIDConfig>
        <SSID>
            <name>{ssid}</name>
        </SSID>
    </SSIDConfig>
    <connectionType>ESS</connectionType>
    <connectionMode>auto</connectionMode>
    <MSM>
        <security>
            <authEncryption>
                <authentication>open</authentication>
                <encryption>WEP</encryption>
                <useOneX>false</useOneX>
            </authEncryption>
            <sharedKey>
                <keyType>networkKey</keyType>
                <protected>false</protected>
                <keyMaterial>{password}</keyMaterial>
            </sharedKey>
        </security>
    </MSM>
</WLANProfile>"""
        
        else:  # WPA2PSK (default)
            xml = f"""<?xml version="1.0"?>
<WLANProfile xmlns="http://www.microsoft.com/networking/WLAN/profile/v1">
    <name>{ssid}</name>
    <SSIDConfig>
        <SSID>
            <name>{ssid}</name>
        </SSID>
    </SSIDConfig>
    <connectionType>ESS</connectionType>
    <connectionMode>auto</connectionMode>
    <MSM>
        <security>
            <authEncryption>
                <authentication>WPA2PSK</authentication>
                <encryption>AES</encryption>
                <useOneX>false</useOneX>
            </authEncryption>
            <sharedKey>
                <keyType>passPhrase</keyType>
                <protected>false</protected>
                <keyMaterial>{password}</keyMaterial>
            </sharedKey>
        </security>
    </MSM>
</WLANProfile>"""
        
        return xml
    
    @staticmethod
    def connect_to_wifi(ssid: str, password: str = "", security: str = 'WPA2PSK') -> Tuple[bool, str]:
        """
        Connect to a WiFi network on Windows
        
        Args:
            ssid: Network SSID
            password: Network password
            security: Security type
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            # Create profile XML
            profile_xml = WiFiHandler.create_wifi_profile_xml(ssid, password, security)
            
            # Save to temporary file
            with tempfile.NamedTemporaryFile(mode='w', suffix='.xml', delete=False) as f:
                temp_file = f.name
                f.write(profile_xml)
            
            try:
                # Add WiFi profile using netsh
                result = subprocess.run(
                    ['netsh', 'wlan', 'add', 'profile', f'filename={temp_file}'],
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                
                if result.returncode != 0:
                    return False, f"Failed to add WiFi profile: {result.stderr}"
                
                # Connect to the network
                result = subprocess.run(
                    ['netsh', 'wlan', 'connect', f'name={ssid}'],
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                
                if result.returncode != 0:
                    return False, f"Failed to connect: {result.stderr}"
                
                return True, f"Successfully connected to {ssid}"
                
            finally:
                # Clean up temporary file
                try:
                    os.unlink(temp_file)
                except:
                    pass
                    
        except subprocess.TimeoutExpired:
            return False, "Connection timeout"
        except Exception as e:
            return False, f"Error: {str(e)}"
    
    @staticmethod
    def connect_from_qr(qr_data: str) -> Tuple[bool, str]:
        """
        Parse WiFi QR and connect to the network
        
        Args:
            qr_data: WiFi QR code data
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        # Parse QR code
        wifi_info = WiFiHandler.parse_wifi_qr(qr_data)
        
        if not wifi_info:
            return False, "Invalid WiFi QR code format"
        
        # Connect
        return WiFiHandler.connect_to_wifi(
            wifi_info['ssid'],
            wifi_info['password'],
            wifi_info['security']
        )
    
    @staticmethod
    def get_current_wifi() -> Optional[str]:
        """
        Get currently connected WiFi SSID
        
        Returns:
            SSID string or None if not connected
        """
        try:
            result = subprocess.run(
                ['netsh', 'wlan', 'show', 'interfaces'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                # Parse output for SSID
                for line in result.stdout.split('\n'):
                    if 'SSID' in line and 'BSSID' not in line:
                        ssid = line.split(':', 1)[1].strip()
                        return ssid
            
            return None
        except:
            return None

