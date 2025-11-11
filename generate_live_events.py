#!/usr/bin/env python3
"""
Generate continuous live events for dashboard testing
"""

import asyncio
import aiohttp
import random
import time
from datetime import datetime

class LiveEventGenerator:
    def __init__(self):
        self.backend_url = "http://localhost:8000"
        self.session = None
        
        # Demo data
        self.ips = ["10.0.0.50", "172.16.0.25", "203.0.113.10", "198.51.100.5"]
        self.users = ["admin", "user1", "guest", "service", "test"]
        self.event_types = [
            "failed_login", "successful_login", "suspicious_process", 
            "network_connection", "file_access", "system_login"
        ]
        
    async def start(self):
        self.session = aiohttp.ClientSession()
        print("🔥 Live Event Generator Started")
        print("📊 Dashboard: http://localhost:8080")
        print("⏹️  Press Ctrl+C to stop")
        print()
        
    async def stop(self):
        if self.session:
            await self.session.close()
            
    async def send_event(self, event_data):
        try:
            url = f"{self.backend_url}/api/events/"
            async with self.session.post(url, json=event_data) as response:
                if response.status == 200:
                    result = await response.json()
                    severity = result.get('severity', 'unknown')
                    risk_score = result.get('risk_score', 0)
                    
                    # Color coding
                    colors = {'low': '🟢', 'medium': '🟡', 'high': '🟠', 'critical': '🔴'}
                    color = colors.get(severity, '⚪')
                    
                    timestamp = datetime.now().strftime("%H:%M:%S")
                    print(f"{timestamp} | {event_data['event_type']:15s} | {event_data['source_ip']:15s} | {color} {severity:8s} | Risk: {risk_score:3d}")
                    return True
                    
        except Exception as e:
            print(f"❌ Error: {e}")
            return False
            
    async def generate_random_event(self):
        event_type = random.choice(self.event_types)
        source_ip = random.choice(self.ips)
        
        event = {
            "event_type": event_type,
            "source_ip": source_ip,
            "raw_data": f"Live demo event: {event_type} from {source_ip}"
        }
        
        # Add user for login events
        if "login" in event_type:
            event["username"] = random.choice(self.users)
            
        await self.send_event(event)
        
    async def run_continuous(self):
        print("Time     | Event Type      | Source IP       | Severity | Risk Score")
        print("-" * 75)
        
        try:
            while True:
                await self.generate_random_event()
                
                # Random delay between 2-8 seconds for realistic timing
                delay = random.uniform(2, 8)
                await asyncio.sleep(delay)
                
        except KeyboardInterrupt:
            print("\n⏹️  Event generation stopped")

async def main():
    generator = LiveEventGenerator()
    
    try:
        await generator.start()
        await generator.run_continuous()
    finally:
        await generator.stop()

if __name__ == "__main__":
    asyncio.run(main())