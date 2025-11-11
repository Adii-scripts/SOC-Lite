#!/usr/bin/env python3
"""
Real-Time Attack Monitor
Shows live security events and alerts from the SOC system
"""

import asyncio
import aiohttp
import json
from datetime import datetime


class AttackMonitor:
    def __init__(self, backend_url="http://localhost:8000"):
        self.backend_url = backend_url
        self.session = None
        self.last_event_id = 0
        
    async def start(self):
        """Start the monitor"""
        self.session = aiohttp.ClientSession()
        print("🔍 SOC Lite Real-Time Attack Monitor")
        print("=" * 50)
        print(f"📡 Monitoring: {self.backend_url}")
        print("🎯 Watching for: Brute force attacks, alerts, and IP blocks")
        print()
        
    async def stop(self):
        """Stop the monitor"""
        if self.session:
            await self.session.close()
            
    async def get_recent_events(self):
        """Get recent security events"""
        try:
            async with self.session.get(f"{self.backend_url}/api/events/?limit=10") as response:
                if response.status == 200:
                    events = await response.json()
                    return events
                return []
        except Exception as e:
            print(f"❌ Error fetching events: {e}")
            return []
            
    async def get_recent_alerts(self):
        """Get recent alerts"""
        try:
            async with self.session.get(f"{self.backend_url}/api/alerts/?limit=5") as response:
                if response.status == 200:
                    alerts = await response.json()
                    return alerts
                return []
        except Exception as e:
            print(f"❌ Error fetching alerts: {e}")
            return []
            
    async def get_blocked_ips(self):
        """Get blocked IPs"""
        try:
            async with self.session.get(f"{self.backend_url}/api/blocks/") as response:
                if response.status == 200:
                    blocks = await response.json()
                    return blocks
                return []
        except Exception as e:
            print(f"❌ Error fetching blocks: {e}")
            return []
            
    def format_event(self, event):
        """Format event for display"""
        timestamp = datetime.fromisoformat(event['timestamp'].replace('Z', '+00:00'))
        time_str = timestamp.strftime('%H:%M:%S')
        
        severity_colors = {
            'low': '🟢',
            'medium': '🟡',
            'high': '🟠', 
            'critical': '🔴'
        }
        
        color = severity_colors.get(event['severity'], '⚪')
        
        return (f"{time_str} | {color} {event['severity'].upper():8s} | "
                f"{event['source_ip']:15s} | {event['event_type']:20s} | "
                f"Risk: {event['risk_score']:3d}")
                
    async def monitor_live(self):
        """Monitor live security events"""
        print("Time     | Severity | Source IP       | Event Type           | Risk Score")
        print("-" * 80)
        
        try:
            while True:
                # Get recent events
                events = await self.get_recent_events()
                
                # Show new events
                for event in reversed(events):  # Show oldest first
                    if event['id'] > self.last_event_id:
                        print(self.format_event(event))
                        self.last_event_id = event['id']
                        
                        # Show special messages for high-risk events
                        if event['risk_score'] >= 100:
                            print(f"    🚨 CRITICAL: {event['source_ip']} will be permanently blocked!")
                        elif event['risk_score'] >= 61:
                            print(f"    ⚠️  HIGH RISK: {event['source_ip']} will be auto-blocked!")
                
                await asyncio.sleep(2)  # Check every 2 seconds
                
        except KeyboardInterrupt:
            print("\n⏹️  Monitoring stopped")
            
    async def show_current_status(self):
        """Show current system status"""
        print("📊 Current Security Status")
        print("-" * 30)
        
        # Recent events
        events = await self.get_recent_events()
        print(f"\n🔥 Recent Events ({len(events)}):")
        if events:
            print("Time     | Severity | Source IP       | Event Type")
            print("-" * 60)
            for event in events[:5]:
                timestamp = datetime.fromisoformat(event['timestamp'].replace('Z', '+00:00'))
                time_str = timestamp.strftime('%H:%M:%S')
                severity_colors = {'low': '🟢', 'medium': '🟡', 'high': '🟠', 'critical': '🔴'}
                color = severity_colors.get(event['severity'], '⚪')
                print(f"{time_str} | {color} {event['severity'].upper():8s} | {event['source_ip']:15s} | {event['event_type']}")
        else:
            print("   No recent events")
            
        # Recent alerts
        alerts = await self.get_recent_alerts()
        print(f"\n⚠️  Active Alerts ({len(alerts)}):")
        if alerts:
            for alert in alerts[:3]:
                timestamp = datetime.fromisoformat(alert['timestamp'].replace('Z', '+00:00'))
                time_str = timestamp.strftime('%H:%M:%S')
                print(f"   {time_str} | {alert['severity'].upper()} | {alert['source_ip']} | {alert['message']}")
        else:
            print("   No active alerts")
            
        # Blocked IPs
        blocks = await self.get_blocked_ips()
        active_blocks = [b for b in blocks if b['is_active']]
        print(f"\n🚫 Blocked IPs ({len(active_blocks)}):")
        if active_blocks:
            for block in active_blocks[:5]:
                timestamp = datetime.fromisoformat(block['blocked_at'].replace('Z', '+00:00'))
                time_str = timestamp.strftime('%H:%M:%S')
                status = "PERMANENT" if block['is_permanent'] else "TEMPORARY"
                print(f"   {time_str} | {block['ip_address']:15s} | {status:9s} | {block['reason']}")
        else:
            print("   No blocked IPs")


async def main():
    monitor = AttackMonitor()
    
    try:
        await monitor.start()
        
        print("Choose monitoring mode:")
        print("1. Live Monitor (real-time events)")
        print("2. Current Status (snapshot)")
        
        choice = input("\nEnter choice (1-2): ").strip()
        
        if choice == "1":
            print("\n🔴 LIVE MONITORING - Press Ctrl+C to stop")
            print("Run brute force attacks in another terminal to see real-time detection!")
            print()
            await monitor.monitor_live()
        elif choice == "2":
            await monitor.show_current_status()
        else:
            print("Invalid choice")
            
    except KeyboardInterrupt:
        print("\n⏹️  Monitor stopped")
    finally:
        await monitor.stop()


if __name__ == "__main__":
    asyncio.run(main())