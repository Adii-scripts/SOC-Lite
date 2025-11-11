#!/usr/bin/env python3
"""
SOC Lite Lightweight Agent
Monitors local system and sends security events to central SOC server
"""

import asyncio
import aiohttp
import json
import psutil
import platform
import socket
import subprocess
import time
from datetime import datetime
import logging
import os
import sys

# Configuration
SOC_SERVER_URL = os.getenv('SOC_SERVER_URL', 'http://192.168.1.100:8000')
AGENT_ID = socket.gethostname()
CHECK_INTERVAL = 30  # seconds
LOG_FILE = '/var/log/soc-agent.log' if platform.system() != 'Windows' else 'C:\\soc-agent.log'

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class SOCAgent:
    def __init__(self):
        self.session = None
        self.system_info = self.get_system_info()
        self.last_login_check = time.time()
        
    async def start(self):
        """Start the SOC agent"""
        self.session = aiohttp.ClientSession()
        logger.info(f"SOC Agent started on {AGENT_ID}")
        logger.info(f"Reporting to: {SOC_SERVER_URL}")
        
        # Send initial heartbeat
        await self.send_heartbeat()
        
        # Start monitoring loops
        await asyncio.gather(
            self.monitor_system_health(),
            self.monitor_login_attempts(),
            self.monitor_network_connections(),
            self.monitor_processes(),
            self.send_periodic_heartbeat()
        )
        
    async def stop(self):
        """Stop the agent"""
        if self.session:
            await self.session.close()
        logger.info("SOC Agent stopped")
        
    def get_system_info(self):
        """Get basic system information"""
        return {
            'hostname': socket.gethostname(),
            'platform': platform.system(),
            'platform_version': platform.version(),
            'architecture': platform.architecture()[0],
            'cpu_count': psutil.cpu_count(),
            'memory_total': psutil.virtual_memory().total,
            'ip_address': self.get_local_ip()
        }
        
    def get_local_ip(self):
        """Get local IP address"""
        try:
            # Connect to a remote address to determine local IP
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except:
            return "127.0.0.1"
            
    async def send_event(self, event_data):
        """Send security event to SOC server"""
        try:
            # Add agent metadata
            event_data.update({
                'agent_id': AGENT_ID,
                'agent_ip': self.system_info['ip_address'],
                'timestamp': datetime.utcnow().isoformat(),
                'source_ip': self.system_info['ip_address']
            })
            
            url = f"{SOC_SERVER_URL}/api/events/"
            async with self.session.post(url, json=event_data, timeout=10) as response:
                if response.status == 200:
                    result = await response.json()
                    logger.debug(f"Event sent successfully: {event_data['event_type']}")
                    return True
                else:
                    logger.warning(f"Failed to send event: {response.status}")
                    return False
                    
        except Exception as e:
            logger.error(f"Error sending event: {e}")
            return False
            
    async def send_heartbeat(self):
        """Send heartbeat to show agent is alive"""
        heartbeat_data = {
            'event_type': 'agent_heartbeat',
            'system_info': self.system_info,
            'cpu_percent': psutil.cpu_percent(),
            'memory_percent': psutil.virtual_memory().percent,
            'disk_percent': psutil.disk_usage('/').percent if platform.system() != 'Windows' else psutil.disk_usage('C:').percent,
            'raw_data': f"Agent {AGENT_ID} heartbeat - System healthy"
        }
        
        await self.send_event(heartbeat_data)
        
    async def monitor_system_health(self):
        """Monitor system health metrics"""
        while True:
            try:
                # Check CPU usage
                cpu_percent = psutil.cpu_percent(interval=1)
                if cpu_percent > 90:
                    await self.send_event({
                        'event_type': 'high_cpu_usage',
                        'cpu_percent': cpu_percent,
                        'raw_data': f"High CPU usage detected: {cpu_percent}%"
                    })
                
                # Check memory usage
                memory = psutil.virtual_memory()
                if memory.percent > 90:
                    await self.send_event({
                        'event_type': 'high_memory_usage',
                        'memory_percent': memory.percent,
                        'raw_data': f"High memory usage detected: {memory.percent}%"
                    })
                
                # Check disk usage
                disk_path = '/' if platform.system() != 'Windows' else 'C:'
                disk = psutil.disk_usage(disk_path)
                if disk.percent > 90:
                    await self.send_event({
                        'event_type': 'high_disk_usage',
                        'disk_percent': disk.percent,
                        'raw_data': f"High disk usage detected: {disk.percent}%"
                    })
                    
                await asyncio.sleep(60)  # Check every minute
                
            except Exception as e:
                logger.error(f"Error monitoring system health: {e}")
                await asyncio.sleep(60)
                
    async def monitor_login_attempts(self):
        """Monitor login attempts (platform specific)"""
        while True:
            try:
                if platform.system() == 'Linux':
                    await self.monitor_linux_logins()
                elif platform.system() == 'Windows':
                    await self.monitor_windows_logins()
                elif platform.system() == 'Darwin':  # macOS
                    await self.monitor_macos_logins()
                    
                await asyncio.sleep(30)
                
            except Exception as e:
                logger.error(f"Error monitoring login attempts: {e}")
                await asyncio.sleep(30)
                
    async def monitor_linux_logins(self):
        """Monitor Linux login attempts via auth.log"""
        try:
            # Check auth.log for recent entries
            result = subprocess.run(['tail', '-n', '50', '/var/log/auth.log'], 
                                  capture_output=True, text=True, timeout=10)
            
            for line in result.stdout.split('\n'):
                if 'Failed password' in line:
                    # Extract username and IP if possible
                    parts = line.split()
                    username = 'unknown'
                    for i, part in enumerate(parts):
                        if part == 'user' and i + 1 < len(parts):
                            username = parts[i + 1]
                            break
                    
                    await self.send_event({
                        'event_type': 'failed_login',
                        'username': username,
                        'raw_data': line.strip()
                    })
                    
        except Exception as e:
            logger.debug(f"Could not monitor Linux logins: {e}")
            
    async def monitor_windows_logins(self):
        """Monitor Windows login attempts via Event Log"""
        try:
            # Use PowerShell to check Windows Event Log
            ps_command = """
            Get-WinEvent -FilterHashtable @{LogName='Security'; ID=4625} -MaxEvents 10 | 
            Select-Object TimeCreated, Message | ConvertTo-Json
            """
            
            result = subprocess.run(['powershell', '-Command', ps_command], 
                                  capture_output=True, text=True, timeout=15)
            
            if result.returncode == 0 and result.stdout:
                events = json.loads(result.stdout)
                if isinstance(events, list):
                    for event in events:
                        await self.send_event({
                            'event_type': 'failed_login',
                            'raw_data': f"Windows login failure: {event.get('Message', '')[:200]}"
                        })
                        
        except Exception as e:
            logger.debug(f"Could not monitor Windows logins: {e}")
            
    async def monitor_macos_logins(self):
        """Monitor macOS login attempts via system log"""
        try:
            # Check system log for authentication failures
            result = subprocess.run(['log', 'show', '--predicate', 
                                   'eventMessage CONTAINS "authentication failure"', 
                                   '--last', '5m'], 
                                  capture_output=True, text=True, timeout=10)
            
            for line in result.stdout.split('\n'):
                if 'authentication failure' in line.lower():
                    await self.send_event({
                        'event_type': 'failed_login',
                        'raw_data': line.strip()[:200]
                    })
                    
        except Exception as e:
            logger.debug(f"Could not monitor macOS logins: {e}")
            
    async def monitor_network_connections(self):
        """Monitor suspicious network connections"""
        while True:
            try:
                connections = psutil.net_connections(kind='inet')
                
                # Look for suspicious patterns
                connection_counts = {}
                for conn in connections:
                    if conn.raddr:  # Has remote address
                        remote_ip = conn.raddr.ip
                        connection_counts[remote_ip] = connection_counts.get(remote_ip, 0) + 1
                
                # Alert on high connection counts to single IP
                for ip, count in connection_counts.items():
                    if count > 20:  # More than 20 connections to same IP
                        await self.send_event({
                            'event_type': 'suspicious_network_activity',
                            'target_ip': ip,
                            'connection_count': count,
                            'raw_data': f"High connection count to {ip}: {count} connections"
                        })
                
                await asyncio.sleep(120)  # Check every 2 minutes
                
            except Exception as e:
                logger.error(f"Error monitoring network connections: {e}")
                await asyncio.sleep(120)
                
    async def monitor_processes(self):
        """Monitor for suspicious processes"""
        suspicious_processes = [
            'nmap', 'masscan', 'nikto', 'sqlmap', 'metasploit',
            'nc', 'netcat', 'socat', 'wireshark', 'tcpdump'
        ]
        
        while True:
            try:
                for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
                    try:
                        proc_name = proc.info['name'].lower()
                        cmdline = ' '.join(proc.info['cmdline'] or []).lower()
                        
                        # Check for suspicious process names
                        for suspicious in suspicious_processes:
                            if suspicious in proc_name or suspicious in cmdline:
                                await self.send_event({
                                    'event_type': 'suspicious_process',
                                    'process_name': proc.info['name'],
                                    'command_line': ' '.join(proc.info['cmdline'] or [])[:200],
                                    'raw_data': f"Suspicious process detected: {proc.info['name']}"
                                })
                                
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        continue
                        
                await asyncio.sleep(60)  # Check every minute
                
            except Exception as e:
                logger.error(f"Error monitoring processes: {e}")
                await asyncio.sleep(60)
                
    async def send_periodic_heartbeat(self):
        """Send periodic heartbeat every 5 minutes"""
        while True:
            await asyncio.sleep(300)  # 5 minutes
            await self.send_heartbeat()


async def main():
    agent = SOCAgent()
    
    try:
        await agent.start()
    except KeyboardInterrupt:
        logger.info("Received shutdown signal")
    finally:
        await agent.stop()


if __name__ == "__main__":
    # Ensure we have required permissions
    if platform.system() in ['Linux', 'Darwin'] and os.geteuid() != 0:
        logger.warning("Agent running without root privileges - some monitoring may be limited")
    
    asyncio.run(main())