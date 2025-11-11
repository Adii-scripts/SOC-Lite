#!/usr/bin/env python3
"""
Quick nmap attack demo - fast version
"""

import asyncio
import aiohttp
from datetime import datetime

async def main():
    print("🎯 Quick NMAP Attack Demo")
    print("=" * 60)
    
    attacker_ip = "203.0.113.50"
    target_ip = "192.168.1.100"
    
    # Top 10 most commonly scanned ports
    ports = [22, 23, 80, 443, 3306, 3389, 5432, 8080, 27017, 6379]
    
    async with aiohttp.ClientSession() as session:
        print(f"\n🔍 Simulating: nmap -sS {target_ip}")
        print(f"📍 From: {attacker_ip}\n")
        
        tasks = []
        for port in ports:
            event_data = {
                "event_type": "port_scan",
                "source_ip": attacker_ip,
                "target_ip": target_ip,
                "port": port,
                "process_name": "nmap",
                "command_line": f"nmap -sS {target_ip}",
                "raw_data": f"Port scan on {port}"
            }
            
            async def send_scan(data, p):
                async with session.post("http://localhost:8000/api/events/", json=data) as resp:
                    if resp.status == 200:
                        result = await resp.json()
                        severity = result.get('severity', 'unknown')
                        risk = result.get('risk_score', 0)
                        colors = {'low': '🟢', 'medium': '🟡', 'high': '🟠', 'critical': '🔴'}
                        color = colors.get(severity, '⚪')
                        print(f"Port {p:5d} | {color} {severity:8s} | Risk: {risk:3d}")
            
            tasks.append(send_scan(event_data, port))
        
        await asyncio.gather(*tasks)
    
    print("\n" + "=" * 60)
    print("✅ Attack simulation complete!")
    print("📊 Check dashboard: http://localhost:3000")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(main())
