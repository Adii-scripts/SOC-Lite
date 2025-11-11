import asyncio
import platform
import re
from datetime import datetime, timedelta
from collections import defaultdict
from typing import Dict, List
from monitors.base_monitor import BaseMonitor
from config import config


class AuthMonitor(BaseMonitor):
    """Authentication monitoring for failed/successful logins"""
    
    def __init__(self, event_sender):
        super().__init__(event_sender, "auth")
        self.failed_attempts = defaultdict(list)  # IP -> [timestamps]
        self.system = platform.system()
        
    async def monitor_loop(self):
        """Main authentication monitoring loop"""
        while self.running:
            try:
                if self.system == "Windows":
                    await self._monitor_windows_auth()
                else:
                    await self._monitor_linux_auth()
                
                # Clean old failed attempts
                await self._cleanup_old_attempts()
                
                await asyncio.sleep(config.auth_check_interval)
                
            except Exception as e:
                self.logger.error(f"Error in auth monitoring: {e}")
                await asyncio.sleep(30)
    
    async def _monitor_linux_auth(self):
        """Monitor Linux authentication logs"""
        try:
            # Read auth.log for recent entries
            import subprocess
            
            # Get recent auth events
            cmd = ["tail", "-n", "100", "/var/log/auth.log"]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                await self._parse_linux_auth_logs(result.stdout)
                
        except subprocess.TimeoutExpired:
            self.logger.warning("Auth log read timeout")
        except FileNotFoundError:
            # Try alternative log locations
            await self._try_alternative_linux_logs()
        except Exception as e:
            self.logger.error(f"Error reading Linux auth logs: {e}")
    
    async def _try_alternative_linux_logs(self):
        """Try alternative Linux log locations"""
        alt_paths = ["/var/log/secure", "/var/log/messages"]
        
        for path in alt_paths:
            try:
                import subprocess
                cmd = ["tail", "-n", "50", path]
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
                
                if result.returncode == 0:
                    await self._parse_linux_auth_logs(result.stdout)
                    break
                    
            except Exception:
                continue
    
    async def _parse_linux_auth_logs(self, log_content: str):
        """Parse Linux authentication logs"""
        lines = log_content.strip().split('\n')
        
        for line in lines:
            if not line.strip():
                continue
                
            # Failed SSH login
            if "Failed password" in line or "authentication failure" in line:
                ip_match = re.search(r'from (\d+\.\d+\.\d+\.\d+)', line)
                user_match = re.search(r'user (\w+)', line)
                
                if ip_match:
                    source_ip = ip_match.group(1)
                    username = user_match.group(1) if user_match else "unknown"
                    
                    await self._handle_failed_login(source_ip, username)
            
            # Successful SSH login
            elif "Accepted password" in line or "Accepted publickey" in line:
                ip_match = re.search(r'from (\d+\.\d+\.\d+\.\d+)', line)
                user_match = re.search(r'for (\w+)', line)
                
                if ip_match:
                    source_ip = ip_match.group(1)
                    username = user_match.group(1) if user_match else "unknown"
                    
                    await self._handle_successful_login(source_ip, username)
    
    async def _monitor_windows_auth(self):
        """Monitor Windows authentication events"""
        try:
            # Use PowerShell to query Windows Event Log
            import subprocess
            
            # Query for failed logon events (Event ID 4625)
            ps_cmd = [
                "powershell", "-Command",
                "Get-WinEvent -FilterHashtable @{LogName='Security'; ID=4625} -MaxEvents 50 | Select-Object TimeCreated, Message"
            ]
            
            result = subprocess.run(ps_cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                await self._parse_windows_auth_logs(result.stdout, "failed")
            
            # Query for successful logon events (Event ID 4624)
            ps_cmd = [
                "powershell", "-Command",
                "Get-WinEvent -FilterHashtable @{LogName='Security'; ID=4624} -MaxEvents 50 | Select-Object TimeCreated, Message"
            ]
            
            result = subprocess.run(ps_cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                await self._parse_windows_auth_logs(result.stdout, "success")
                
        except subprocess.TimeoutExpired:
            self.logger.warning("Windows auth log query timeout")
        except Exception as e:
            self.logger.error(f"Error reading Windows auth logs: {e}")
    
    async def _parse_windows_auth_logs(self, log_content: str, event_type: str):
        """Parse Windows authentication logs"""
        # Simple parsing - in production, use proper Windows Event Log APIs
        lines = log_content.strip().split('\n')
        
        for line in lines:
            if "Source Network Address" in line:
                ip_match = re.search(r'(\d+\.\d+\.\d+\.\d+)', line)
                if ip_match:
                    source_ip = ip_match.group(1)
                    
                    if event_type == "failed":
                        await self._handle_failed_login(source_ip, "windows_user")
                    else:
                        await self._handle_successful_login(source_ip, "windows_user")
    
    async def _handle_failed_login(self, source_ip: str, username: str):
        """Handle failed login attempt"""
        now = datetime.utcnow()
        
        # Add to failed attempts
        self.failed_attempts[source_ip].append(now)
        
        # Check for brute force
        recent_failures = [
            ts for ts in self.failed_attempts[source_ip]
            if now - ts <= timedelta(minutes=1)
        ]
        
        if len(recent_failures) >= config.failed_login_threshold:
            # Brute force detected
            await self.send_event(
                "brute_force",
                source_ip=source_ip,
                username=username,
                attempt_count=len(recent_failures)
            )
        else:
            # Regular failed login
            await self.send_event(
                "failed_login",
                source_ip=source_ip,
                username=username
            )
    
    async def _handle_successful_login(self, source_ip: str, username: str):
        """Handle successful login"""
        # Check if it's odd hours (10 PM - 6 AM)
        current_hour = datetime.utcnow().hour
        is_odd_hour = current_hour >= 22 or current_hour <= 6
        
        event_type = "odd_hour_login" if is_odd_hour else "successful_login"
        
        await self.send_event(
            event_type,
            source_ip=source_ip,
            username=username
        )
    
    async def _cleanup_old_attempts(self):
        """Clean up old failed login attempts"""
        cutoff = datetime.utcnow() - timedelta(hours=1)
        
        for ip in list(self.failed_attempts.keys()):
            self.failed_attempts[ip] = [
                ts for ts in self.failed_attempts[ip]
                if ts > cutoff
            ]
            
            if not self.failed_attempts[ip]:
                del self.failed_attempts[ip]