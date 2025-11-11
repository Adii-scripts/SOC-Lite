#!/usr/bin/env python3
"""
Real Network Traffic Monitor
Detects actual network attacks like nmap scans and sends events to SOC Lite
"""

import asyncio
import aiohttp
import json
import subprocess
import time
from datetime import datetime
from collections import defaultdict, deque
import re


class NetworkMonitor:
    def __init__(self, backend_url="http://localhost:8000"):
        self.backend_url = backend_url
        self.session = None
        
        # Track connection attempts per IP
        self.connection_tracker = defaultdict(lambda: deque(maxlen=100))
        self.port_scan_threshold = 10  # ports scanned in short time
        self.time_window = 30  # seconds
        
    async def start(self):
        """Start the network monitor"""
        self.session = aiohttp.ClientSession()
        print("🔍 Real Network Monitor Started")
        print(f"📡 Backend URL: {self.backend_url}")
        print("🎯 Monitoring for real network attacks...")
        
    async def stop(self):
        """Stop the monitor"""
        if self.session:
            await self.session.close()
        print("🛑 Network Monitor Stopped")
        
    async def send_event(self, event_data):
        """Send detected event to SOC backend"""
        try:
            url = f"{self.backend_url}/api/events/"
            async with self.session.post(url, json=event_data) as response:
                if response.status == 200:
                    result = await response.json()
                    print(f"🚨 ATTACK DETECTED: {event_data['event_type']} from {event_data['source_ip']} -> {result.get('severity', 'unknown')} severity")
                    return True
                else:
                    print(f"❌ Failed to send event: {response.status}")
                    return False
        except Exception as e:
            print(f"❌ Error sending event: {e}")
            return False
            
    def monitor_netstat(self):
        """Monitor network connections using netstat"""
        try:
            # Get current network connections
            result = subprocess.run(['netstat', '-an'], capture_output=True, text=True)
            if result.returncode != 0:
                return []
                
            connections = []
            for line in result.stdout.split('\n'):
                # Look for TCP connections
                if 'tcp' in line.lower() and ('ESTABLISHED' in line or 'SYN_SENT' in line):
                    parts = line.split()
                    if len(parts) >= 4:
                        local_addr = parts[3]
                        foreign_addr = parts[4]
                        
                        # Extract IP and port
                        if '.' in foreign_addr and ':' in foreign_addr:
                            ip_port = foreign_addr.rsplit(':', 1)
                            if len(ip_port) == 2:
                                ip, port = ip_port
                                if ip != '127.0.0.1' and ip != '0.0.0.0':
                                    connections.append((ip, port))
                                    
            return connections
        except Exception as e:
            print(f"Error monitoring netstat: {e}")
            return []
            
    def monitor_lsof(self):
        """Monitor network connections using lsof"""
        try:
            # Monitor network connections to our services
            result = subprocess.run(['lsof', '-i', 'TCP:3000,TCP:8000,TCP:5432,TCP:6379'], 
                                  capture_output=True, text=True)
            if result.returncode != 0:
                return []
                
            connections = []
            for line in result.stdout.split('\n'):
                if '->' in line and 'ESTABLISHED' in line:
                    # Extract source IP from lsof output
                    match = re.search(r'(\d+\.\d+\.\d+\.\d+):(\d+)->', line)
                    if match:
                        ip, port = match.groups()
                        if ip != '127.0.0.1':
                            connections.append((ip, port))
                            
            return connections
        except Exception as e:
            print(f"Error monitoring lsof: {e}")
            return []
            
    async def detect_port_scan(self, ip, port):
        """Detect if an IP is performing a port scan"""
        current_time = time.time()
        
        # Add this connection attempt
        self.connection_tracker[ip].append((port, current_time))
        
        # Clean old entries outside time window
        recent_connections = []
        for p, t in self.connection_tracker[ip]:
            if current_time - t <= self.time_window:
                recent_connections.append((p, t))
                
        self.connection_tracker[ip] = deque(recent_connections, maxlen=100)
        
        # Check for port scan pattern
        unique_ports = set(p for p, t in recent_connections)
        
        if len(unique_ports) >= self.port_scan_threshold:
            # Port scan detected!
            ports_list = sorted(list(unique_ports))
            
            event = {
                "event_type": "port_scan",
                "source_ip": ip,
                "target_ports": ports_list,
                "scan_duration": int(current_time - min(t for p, t in recent_connections)),
                "ports_scanned": len(unique_ports),
                "raw_data": f"Port scan detected from {ip}: {len(unique_ports)} ports scanned in {self.time_window}s window"
            }
            
            await self.send_event(event)
            
            # Clear the tracker to avoid duplicate alerts
            self.connection_tracker[ip].clear()
            
    async def monitor_connections(self):
        """Continuously monitor network connections"""
        print("👀 Starting connection monitoring...")
        
        while True:
            try:
                # Monitor using both netstat and lsof
                connections = self.monitor_netstat() + self.monitor_lsof()
                
                for ip, port in connections:
                    await self.detect_port_scan(ip, port)
                    
                # Also detect rapid connection attempts
                await self.detect_connection_flood(connections)
                
                await asyncio.sleep(1)  # Check every second
                
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"Error in connection monitoring: {e}")
                await asyncio.sleep(5)
                
    async def detect_connection_flood(self, connections):
        """Detect connection flooding attacks"""
        # Count connections per IP in the last few seconds
        ip_counts = defaultdict(int)
        for ip, port in connections:
            ip_counts[ip] += 1
            
        for ip, count in ip_counts.items():
            if count > 20:  # More than 20 connections from same IP
                event = {
                    "event_type": "connection_flood",
                    "source_ip": ip,
                    "connection_count": count,
                    "raw_data": f"Connection flood detected from {ip}: {count} simultaneous connections"
                }
                await self.send_event(event)
                
    async def monitor_nmap_processes(self):
        """Monitor for nmap processes running on the system"""
        print("🔍 Monitoring for nmap processes...")
        
        while True:
            try:
                # Check for nmap processes
                result = subprocess.run(['ps', 'aux'], capture_output=True, text=True)
                
                for line in result.stdout.split('\n'):
                    if 'nmap' in line and 'python' not in line:  # Exclude this script
                        # Extract nmap command details
                        parts = line.split()
                        if len(parts) > 10:
                            command = ' '.join(parts[10:])
                            
                            # Extract target from nmap command
                            target_match = re.search(r'(\d+\.\d+\.\d+\.\d+|localhost|[\w.-]+\.\w+)', command)
                            target = target_match.group(1) if target_match else "unknown"
                            
                            event = {
                                "event_type": "nmap_scan_detected",
                                "source_ip": "127.0.0.1",  # Local scan
                                "target": target,
                                "scan_command": command,
                                "raw_data": f"Nmap scan process detected: {command}"
                            }
                            
                            await self.send_event(event)
                            
                await asyncio.sleep(2)  # Check every 2 seconds
                
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"Error monitoring nmap processes: {e}")
                await asyncio.sleep(5)


async def main():
    monitor = NetworkMonitor()
    
    try:
        await monitor.start()
        
        # Run multiple monitoring tasks concurrently
        await asyncio.gather(
            monitor.monitor_connections(),
            monitor.monitor_nmap_processes()
        )
        
    except KeyboardInterrupt:
        print("\n⏹️  Stopping network monitor...")
    finally:
        await monitor.stop()


if __name__ == "__main__":
    print("🚀 Starting Real Network Attack Monitor")
    print("This will detect actual nmap scans and network attacks")
    print("Press Ctrl+C to stop")
    print()
    
    asyncio.run(main())