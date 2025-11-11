#!/usr/bin/env python3
"""
Simulate a realistic nmap port scan attack
This simulates what the SOC system would detect if monitoring real network traffic
"""

import asyncio
import aiohttp
import time
from datetime import datetime

class NmapAttackSimulator:
    def __init__(self):
        self.backend_url = "http://localhost:8000"
        self.attacker_ip = "203.0.113.50"  # Simulated attacker
        self.target_ip = "192.168.1.100"   # Your server
        
    async def simulate_nmap_syn_scan(self, session):
        """Simulate: nmap -sS 192.168.1.100"""
        print("\n🔍 Simulating: nmap -sS 192.168.1.100")
        print("   (SYN Stealth Scan - most common)")
        print("-" * 60)
        
        # Common ports that nmap scans by default (top 1000)
        common_ports = [
            21, 22, 23, 25, 53, 80, 110, 111, 135, 139, 143, 443, 445, 993, 995,
            1723, 3306, 3389, 5900, 8080, 8443
        ]
        
        events_sent = 0
        for port in common_ports:
            event_data = {
                "event_type": "port_scan",
                "source_ip": self.attacker_ip,
                "target_ip": self.target_ip,
                "port": port,
                "process_name": "nmap",
                "command_line": f"nmap -sS {self.target_ip}",
                "raw_data": f"SYN scan detected on port {port} from {self.attacker_ip}"
            }
            
            try:
                async with session.post(f"{self.backend_url}/api/events/", json=event_data) as response:
                    if response.status == 200:
                        result = await response.json()
                        severity = result.get('severity', 'unknown')
                        risk_score = result.get('risk_score', 0)
                        
                        colors = {'low': '🟢', 'medium': '🟡', 'high': '🟠', 'critical': '🔴'}
                        color = colors.get(severity, '⚪')
                        
                        events_sent += 1
                        if events_sent % 5 == 0:  # Print every 5th scan
                            print(f"   Port {port:5d} | {color} {severity:8s} | Risk: {risk_score:3d}")
                        
                        # Small delay to simulate real scan timing
                        await asyncio.sleep(0.05)
            except Exception as e:
                print(f"   Error on port {port}: {e}")
        
        print(f"\n   ✅ Scanned {events_sent} ports")
        return events_sent
    
    async def simulate_nmap_aggressive_scan(self, session):
        """Simulate: nmap -A 192.168.1.100"""
        print("\n🔥 Simulating: nmap -A 192.168.1.100")
        print("   (Aggressive Scan - OS detection, version detection, scripts)")
        print("-" * 60)
        
        # Aggressive scan hits multiple ports and services
        aggressive_ports = [21, 22, 23, 25, 80, 443, 3306, 3389, 5432, 8080]
        
        events_sent = 0
        for port in aggressive_ports:
            # Multiple probes per port in aggressive mode
            for probe_type in ["SYN", "Version", "Script"]:
                event_data = {
                    "event_type": "port_scan",
                    "source_ip": self.attacker_ip,
                    "target_ip": self.target_ip,
                    "port": port,
                    "process_name": "nmap",
                    "command_line": f"nmap -A {self.target_ip}",
                    "raw_data": f"Aggressive scan: {probe_type} probe on port {port}"
                }
                
                try:
                    async with session.post(f"{self.backend_url}/api/events/", json=event_data) as response:
                        if response.status == 200:
                            result = await response.json()
                            severity = result.get('severity', 'unknown')
                            risk_score = result.get('risk_score', 0)
                            
                            colors = {'low': '🟢', 'medium': '🟡', 'high': '🟠', 'critical': '🔴'}
                            color = colors.get(severity, '⚪')
                            
                            events_sent += 1
                            print(f"   Port {port:5d} | {probe_type:8s} | {color} {severity:8s} | Risk: {risk_score:3d}")
                            
                            await asyncio.sleep(0.1)
                except Exception as e:
                    print(f"   Error: {e}")
        
        print(f"\n   ✅ Sent {events_sent} aggressive probes")
        return events_sent
    
    async def simulate_nmap_vuln_scan(self, session):
        """Simulate: nmap --script vuln 192.168.1.100"""
        print("\n💀 Simulating: nmap --script vuln 192.168.1.100")
        print("   (Vulnerability Scan - checking for known exploits)")
        print("-" * 60)
        
        vuln_checks = [
            ("CVE-2017-0144", 445, "EternalBlue SMB vulnerability"),
            ("CVE-2014-0160", 443, "Heartbleed SSL vulnerability"),
            ("CVE-2021-44228", 8080, "Log4Shell vulnerability"),
            ("SQL-Injection", 3306, "SQL injection test"),
            ("XSS-Test", 80, "Cross-site scripting test"),
        ]
        
        events_sent = 0
        for vuln_id, port, description in vuln_checks:
            event_data = {
                "event_type": "suspicious_process",
                "source_ip": self.attacker_ip,
                "target_ip": self.target_ip,
                "port": port,
                "process_name": "nmap",
                "command_line": f"nmap --script vuln {self.target_ip}",
                "raw_data": f"Vulnerability scan: {vuln_id} - {description}"
            }
            
            try:
                async with session.post(f"{self.backend_url}/api/events/", json=event_data) as response:
                    if response.status == 200:
                        result = await response.json()
                        severity = result.get('severity', 'unknown')
                        risk_score = result.get('risk_score', 0)
                        
                        colors = {'low': '🟢', 'medium': '🟡', 'high': '🟠', 'critical': '🔴'}
                        color = colors.get(severity, '⚪')
                        
                        events_sent += 1
                        print(f"   {vuln_id:20s} | Port {port:5d} | {color} {severity:8s} | Risk: {risk_score:3d}")
                        
                        await asyncio.sleep(0.2)
            except Exception as e:
                print(f"   Error: {e}")
        
        print(f"\n   ✅ Completed {events_sent} vulnerability checks")
        return events_sent

async def main():
    print("=" * 80)
    print("🎯 NMAP ATTACK SIMULATION")
    print("=" * 80)
    print(f"\n📍 Attacker IP: 203.0.113.50")
    print(f"🎯 Target IP: 192.168.1.100")
    print(f"⏰ Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("\n" + "=" * 80)
    
    simulator = NmapAttackSimulator()
    total_events = 0
    
    async with aiohttp.ClientSession() as session:
        # Phase 1: Initial reconnaissance scan
        print("\n📡 PHASE 1: Reconnaissance")
        events = await simulator.simulate_nmap_syn_scan(session)
        total_events += events
        await asyncio.sleep(2)
        
        # Phase 2: Aggressive scan on discovered ports
        print("\n📡 PHASE 2: Aggressive Enumeration")
        events = await simulator.simulate_nmap_aggressive_scan(session)
        total_events += events
        await asyncio.sleep(2)
        
        # Phase 3: Vulnerability scanning
        print("\n📡 PHASE 3: Vulnerability Assessment")
        events = await simulator.simulate_nmap_vuln_scan(session)
        total_events += events
    
    print("\n" + "=" * 80)
    print("✅ ATTACK SIMULATION COMPLETE")
    print("=" * 80)
    print(f"\n📊 Total Events Generated: {total_events}")
    print(f"⏰ Completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("\n🔍 What to check on your dashboard:")
    print("   • Events page: See all port scan detections")
    print("   • Alerts page: Critical alerts for aggressive scanning")
    print("   • Blocks page: IP 203.0.113.50 may be auto-blocked")
    print("   • Dashboard: Updated statistics and charts")
    print("\n🌐 Dashboard: http://localhost:3000")
    print("=" * 80)

if __name__ == "__main__":
    asyncio.run(main())
