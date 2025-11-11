#!/usr/bin/env python3
"""
Simulate 100 port scan events for dashboard testing
"""

import asyncio
import aiohttp
import random
from datetime import datetime

async def send_port_scan(session, scan_number):
    """Send a single port scan event"""
    source_ips = [
        "203.0.113.10",
        "198.51.100.50",
        "192.0.2.100",
        "172.16.0.25",
        "10.0.0.50"
    ]
    
    ports = [22, 23, 80, 443, 3389, 8080, 3306, 5432, 27017, 6379]
    
    event_data = {
        "event_type": "port_scan",
        "source_ip": random.choice(source_ips),
        "target_ip": "192.168.1.100",
        "port": random.choice(ports),
        "username": None,
        "process_name": "nmap",
        "command_line": f"nmap -sS -p {random.choice(ports)} 192.168.1.100",
        "raw_data": f"Port scan #{scan_number}: Scanning port {random.choice(ports)}"
    }
    
    try:
        async with session.post("http://localhost:8000/api/events/", json=event_data) as response:
            if response.status == 200:
                result = await response.json()
                severity = result.get('severity', 'unknown')
                risk_score = result.get('risk_score', 0)
                
                # Color coding
                colors = {'low': '🟢', 'medium': '🟡', 'high': '🟠', 'critical': '🔴'}
                color = colors.get(severity, '⚪')
                
                print(f"[{scan_number:3d}/100] Port Scan | {event_data['source_ip']:15s} | Port {event_data['port']:5d} | {color} {severity:8s} | Risk: {risk_score:3d}")
            else:
                print(f"[{scan_number:3d}/100] Failed: {response.status}")
    except Exception as e:
        print(f"[{scan_number:3d}/100] Error: {e}")

async def main():
    print("🔥 Port Scan Simulator")
    print("=" * 80)
    print("Simulating 100 port scan events...")
    print("=" * 80)
    print()
    
    async with aiohttp.ClientSession() as session:
        # Send all 100 port scans
        tasks = []
        for i in range(1, 101):
            tasks.append(send_port_scan(session, i))
            
            # Send in batches of 10 to avoid overwhelming the server
            if i % 10 == 0:
                await asyncio.gather(*tasks)
                tasks = []
                await asyncio.sleep(0.5)  # Small delay between batches
        
        # Send any remaining
        if tasks:
            await asyncio.gather(*tasks)
    
    print()
    print("=" * 80)
    print("✅ Completed! 100 port scan events sent.")
    print("📊 Check your dashboard at http://localhost:3000")
    print("=" * 80)

if __name__ == "__main__":
    asyncio.run(main())
