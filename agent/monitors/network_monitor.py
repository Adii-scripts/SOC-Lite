import asyncio
import psutil
import platform
from datetime import datetime, timedelta
from collections import defaultdict
from typing import Dict, Set
from monitors.base_monitor import BaseMonitor
from config import config


class NetworkMonitor(BaseMonitor):
    """Network monitoring for suspicious activity"""
    
    def __init__(self, event_sender):
        super().__init__(event_sender, "network")
        self.connection_history = defaultdict(set)  # IP -> set of ports
        self.connection_timestamps = defaultdict(list)  # IP -> [timestamps]
        self.ping_counts = defaultdict(int)  # IP -> count
        self.last_ping_reset = datetime.utcnow()
        
    async def monitor_loop(self):
        """Main network monitoring loop"""
        while self.running:
            try:
                await self._monitor_connections()
                await self._monitor_ping_flood()
                await self._cleanup_old_data()
                
                await asyncio.sleep(config.network_check_interval)
                
            except Exception as e:
                self.logger.error(f"Error in network monitoring: {e}")
                await asyncio.sleep(30)
    
    async def _monitor_connections(self):
        """Monitor network connections for port scanning"""
        try:
            connections = psutil.net_connections(kind='inet')
            now = datetime.utcnow()
            
            for conn in connections:
                if conn.raddr:  # Remote address exists
                    remote_ip = conn.raddr.ip
                    remote_port = conn.raddr.port
                    
                    # Skip local/private IPs
                    if self._is_private_ip(remote_ip):
                        continue
                    
                    # Track connection
                    self.connection_history[remote_ip].add(remote_port)
                    self.connection_timestamps[remote_ip].append(now)
                    
                    # Check for port scan (10+ unique ports in 30s)
                    recent_connections = [
                        ts for ts in self.connection_timestamps[remote_ip]
                        if now - ts <= timedelta(seconds=30)
                    ]
                    
                    unique_ports = len(self.connection_history[remote_ip])
                    
                    if (len(recent_connections) >= config.port_scan_threshold and 
                        unique_ports >= config.port_scan_threshold):
                        
                        await self.send_event(
                            "port_scan",
                            source_ip=remote_ip,
                            target_ip=self.get_local_ip(),
                            port_count=unique_ports,
                            connection_count=len(recent_connections)
                        )
                        
                        # Reset to avoid spam
                        self.connection_history[remote_ip].clear()
                        self.connection_timestamps[remote_ip].clear()
                    
                    # Regular network connection event
                    elif len(recent_connections) == 1:  # First connection in window
                        await self.send_event(
                            "network_connection",
                            source_ip=remote_ip,
                            target_ip=self.get_local_ip(),
                            port=remote_port
                        )
                        
        except Exception as e:
            self.logger.error(f"Error monitoring connections: {e}")
    
    async def _monitor_ping_flood(self):
        """Monitor for ICMP ping floods"""
        try:
            # Reset ping counts every minute
            now = datetime.utcnow()
            if now - self.last_ping_reset >= timedelta(minutes=1):
                self.ping_counts.clear()
                self.last_ping_reset = now
            
            # In a real implementation, you would capture ICMP packets
            # For demo purposes, we'll simulate based on high connection rates
            for ip, timestamps in self.connection_timestamps.items():
                recent_connections = [
                    ts for ts in timestamps
                    if now - ts <= timedelta(seconds=1)
                ]
                
                if len(recent_connections) >= config.ping_flood_threshold:
                    await self.send_event(
                        "ping_flood",
                        source_ip=ip,
                        target_ip=self.get_local_ip(),
                        packet_count=len(recent_connections)
                    )
                    
        except Exception as e:
            self.logger.error(f"Error monitoring ping flood: {e}")
    
    def _is_private_ip(self, ip: str) -> bool:
        """Check if IP is private/local"""
        try:
            import ipaddress
            ip_obj = ipaddress.ip_address(ip)
            return ip_obj.is_private or ip_obj.is_loopback or ip_obj.is_link_local
        except ValueError:
            return True  # Invalid IP, treat as private
    
    async def _cleanup_old_data(self):
        """Clean up old connection data"""
        cutoff = datetime.utcnow() - timedelta(hours=1)
        
        for ip in list(self.connection_timestamps.keys()):
            # Clean old timestamps
            self.connection_timestamps[ip] = [
                ts for ts in self.connection_timestamps[ip]
                if ts > cutoff
            ]
            
            # Remove empty entries
            if not self.connection_timestamps[ip]:
                del self.connection_timestamps[ip]
                if ip in self.connection_history:
                    del self.connection_history[ip]