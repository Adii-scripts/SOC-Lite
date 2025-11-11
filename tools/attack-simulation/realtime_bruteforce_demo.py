#!/usr/bin/env python3
"""
Real-Time Brute Force Attack Simulation
Demonstrates how SOC Lite detects and responds to brute force attacks
"""

import asyncio
import aiohttp
import time
from datetime import datetime
import json


class BruteForceSimulator:
    def __init__(self, backend_url="http://localhost:8000"):
        self.backend_url = backend_url
        self.session = None
        
    async def start(self):
        """Start the simulator"""
        self.session = aiohttp.ClientSession()
        print("🚨 Real-Time Brute Force Attack Simulator")
        print("=" * 50)
        print(f"📡 Target SOC System: {self.backend_url}")
        print(f"🎯 Attack IP: 192.168.1.100")
        print(f"👤 Target User: admin")
        print()
        
    async def stop(self):
        """Stop the simulator"""
        if self.session:
            await self.session.close()
            
    async def send_failed_login(self, attempt_number, password_tried):
        """Send a failed login attempt"""
        event_data = {
            "event_type": "failed_login",
            "source_ip": "192.168.1.100",
            "username": "admin",
            "raw_data": f"Failed login attempt #{attempt_number} - Password tried: {password_tried}"
        }
        
        try:
            url = f"{self.backend_url}/api/events/"
            async with self.session.post(url, json=event_data) as response:
                if response.status == 200:
                    result = await response.json()
                    severity = result.get('severity', 'unknown')
                    risk_score = result.get('risk_score', 0)
                    
                    # Color coding for severity
                    color_map = {
                        'low': '🟢',
                        'medium': '🟡', 
                        'high': '🟠',
                        'critical': '🔴'
                    }
                    
                    color = color_map.get(severity, '⚪')
                    
                    print(f"Attempt #{attempt_number:2d}: {password_tried:12s} → {color} {severity.upper():8s} (Risk: {risk_score:3d})")
                    
                    # Show escalation messages
                    if risk_score >= 100:
                        print("    🚨 CRITICAL ALERT: IP will be PERMANENTLY BLOCKED!")
                    elif risk_score >= 61:
                        print("    ⚠️  HIGH RISK: IP will be auto-blocked for 60 seconds")
                    elif risk_score >= 31:
                        print("    📢 MEDIUM RISK: Security alert generated")
                        
                    return result
                else:
                    print(f"❌ Failed to send attempt #{attempt_number}: {response.status}")
                    return None
                    
        except Exception as e:
            print(f"❌ Error sending attempt #{attempt_number}: {e}")
            return None
            
    async def check_system_status(self):
        """Check current system status"""
        try:
            # Get current stats
            async with self.session.get(f"{self.backend_url}/api/events/stats") as response:
                if response.status == 200:
                    stats = await response.json()
                    print(f"\n📊 Current System Status:")
                    print(f"   Total Events: {stats.get('total_events', 0)}")
                    print(f"   Active Alerts: {stats.get('active_alerts', 0)}")
                    print(f"   Blocked IPs: {stats.get('blocked_ips', 0)}")
                    
            # Check if our IP is blocked
            async with self.session.get(f"{self.backend_url}/api/blocks/") as response:
                if response.status == 200:
                    blocks = await response.json()
                    our_block = next((b for b in blocks if b['ip_address'] == '192.168.1.100'), None)
                    if our_block:
                        print(f"   🚫 Attack IP Status: BLOCKED ({our_block['reason']})")
                    else:
                        print(f"   ✅ Attack IP Status: Not blocked")
                        
        except Exception as e:
            print(f"❌ Error checking status: {e}")
            
    async def simulate_realistic_brute_force(self):
        """Simulate a realistic brute force attack with common passwords"""
        
        # Common passwords attackers try
        common_passwords = [
            "password", "123456", "admin", "password123", "root", 
            "qwerty", "letmein", "welcome", "monkey", "dragon",
            "password1", "123123", "admin123", "guest", "test"
        ]
        
        print("🔥 Starting Brute Force Attack Simulation...")
        print("Watch how the SOC system detects and escalates the threat!")
        print()
        print("Attempt | Password     | Result   | Risk Score")
        print("-" * 50)
        
        for i, password in enumerate(common_passwords, 1):
            result = await self.send_failed_login(i, password)
            
            # Add realistic delay between attempts
            await asyncio.sleep(1.5)
            
            # Check if we've been blocked
            if result and result.get('risk_score', 0) >= 100:
                print()
                print("🛑 ATTACK STOPPED: IP has been permanently blocked!")
                break
                
        print()
        await self.check_system_status()
        
    async def simulate_rapid_attack(self):
        """Simulate rapid-fire brute force (triggers faster detection)"""
        
        passwords = ["pass", "1234", "admin", "root", "test", "guest", "user", "login"]
        
        print("⚡ Starting RAPID Brute Force Attack...")
        print("This will trigger faster detection due to high frequency!")
        print()
        
        for i, password in enumerate(passwords, 1):
            result = await self.send_failed_login(i, password)
            
            # Very short delay for rapid attack
            await asyncio.sleep(0.3)
            
            if result and result.get('risk_score', 0) >= 100:
                print()
                print("🛑 RAPID ATTACK BLOCKED!")
                break
                
        print()
        await self.check_system_status()


async def main():
    simulator = BruteForceSimulator()
    
    try:
        await simulator.start()
        
        print("Choose attack simulation type:")
        print("1. Realistic Brute Force (slower, more passwords)")
        print("2. Rapid Attack (faster detection)")
        print("3. Custom Attack (you control)")
        
        choice = input("\nEnter choice (1-3): ").strip()
        
        if choice == "1":
            await simulator.simulate_realistic_brute_force()
        elif choice == "2":
            await simulator.simulate_rapid_attack()
        elif choice == "3":
            print("\nCustom Attack Mode - Press Enter to send each attempt, 'q' to quit")
            attempt = 1
            while True:
                password = input(f"Password attempt #{attempt} (or 'q' to quit): ").strip()
                if password.lower() == 'q':
                    break
                    
                result = await simulator.send_failed_login(attempt, password)
                attempt += 1
                
                if result and result.get('risk_score', 0) >= 100:
                    print("🛑 IP has been blocked!")
                    break
        else:
            print("Invalid choice")
            
        print("\n🎯 Demo Complete!")
        print("Check the dashboard at http://localhost:3000 to see the detected events!")
        
    except KeyboardInterrupt:
        print("\n⏹️  Attack simulation stopped")
    finally:
        await simulator.stop()


if __name__ == "__main__":
    asyncio.run(main())