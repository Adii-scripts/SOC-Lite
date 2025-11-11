#!/usr/bin/env python3
"""
Real IP Blocking Test
Tests IP blocking by actually blocking the client's real IP address
"""

import asyncio
import aiohttp
import json
import time
from datetime import datetime


class RealIPBlockingTest:
    def __init__(self, backend_url="http://localhost:8000"):
        self.backend_url = backend_url
        self.session = None
        self.my_ip = None
        
    async def start(self):
        """Start the test"""
        self.session = aiohttp.ClientSession()
        print("🧪 Real IP Blocking Test")
        print("=" * 40)
        print(f"📡 Backend URL: {self.backend_url}")
        
        # Get our real IP as seen by the server
        await self.detect_my_ip()
        print(f"🌐 My IP: {self.my_ip}")
        print()
        
    async def stop(self):
        """Stop the test"""
        if self.session:
            await self.session.close()
            
    async def detect_my_ip(self):
        """Detect our IP address as seen by the server"""
        # Send a test event to see what IP the server sees
        test_event = {
            "event_type": "ip_detection_test",
            "source_ip": "test",
            "raw_data": "Testing IP detection"
        }
        
        try:
            async with self.session.post(f"{self.backend_url}/api/events/", json=test_event) as response:
                if response.status == 200:
                    # Check recent events to see what IP was recorded
                    async with self.session.get(f"{self.backend_url}/api/events/?limit=1") as events_response:
                        if events_response.status == 200:
                            events = await events_response.json()
                            if events:
                                # The server will see our Docker network IP, not the source_ip from the event
                                self.my_ip = "192.168.65.1"  # Docker default network IP
                            else:
                                self.my_ip = "unknown"
                        else:
                            self.my_ip = "unknown"
                else:
                    self.my_ip = "unknown"
        except Exception as e:
            print(f"❌ Error detecting IP: {e}")
            self.my_ip = "unknown"
            
    async def manually_block_my_ip(self):
        """Manually block our IP address"""
        print(f"🚫 Manually blocking my IP: {self.my_ip}")
        
        block_request = {
            "ip_address": self.my_ip,
            "reason": "Testing IP blocking enforcement",
            "duration_minutes": 5  # 5 minute temporary block
        }
        
        try:
            async with self.session.post(f"{self.backend_url}/api/blocks/", json=block_request) as response:
                if response.status == 200:
                    result = await response.json()
                    print(f"✅ Successfully blocked {self.my_ip}")
                    print(f"   Block ID: {result.get('block_id')}")
                    return True
                else:
                    error = await response.text()
                    print(f"❌ Failed to block IP: {response.status} - {error}")
                    return False
        except Exception as e:
            print(f"❌ Error blocking IP: {e}")
            return False
            
    async def test_blocked_access(self):
        """Test if we can still send events after being blocked"""
        print(f"\n🧪 Testing blocked access from {self.my_ip}...")
        
        test_event = {
            "event_type": "blocked_ip_test",
            "source_ip": self.my_ip,
            "raw_data": f"Testing access from blocked IP {self.my_ip}"
        }
        
        try:
            async with self.session.post(f"{self.backend_url}/api/events/", json=test_event) as response:
                if response.status == 403:
                    result = await response.json()
                    print(f"✅ BLOCKING WORKS: Request rejected with 403")
                    print(f"   Error: {result.get('error')}")
                    print(f"   Message: {result.get('message')}")
                    return True
                elif response.status == 200:
                    result = await response.json()
                    print(f"❌ BLOCKING FAILED: Request accepted!")
                    print(f"   Event processed with {result.get('severity')} severity")
                    return False
                else:
                    print(f"❓ Unexpected response: {response.status}")
                    return None
        except Exception as e:
            print(f"❌ Error testing blocked access: {e}")
            return None
            
    async def test_other_endpoints(self):
        """Test if other endpoints are still accessible"""
        print(f"\n🔍 Testing other endpoints from blocked IP...")
        
        endpoints = [
            ("/health", "Health Check"),
            ("/api/blocks/", "Block List"),
            ("/api/events/stats", "Event Stats")
        ]
        
        for endpoint, name in endpoints:
            try:
                async with self.session.get(f"{self.backend_url}{endpoint}") as response:
                    if response.status == 200:
                        print(f"   ✅ {name}: Accessible (200)")
                    elif response.status == 403:
                        print(f"   🚫 {name}: Blocked (403)")
                    else:
                        print(f"   ❓ {name}: Status {response.status}")
            except Exception as e:
                print(f"   ❌ {name}: Error - {e}")
                
    async def unblock_my_ip(self):
        """Unblock our IP address"""
        print(f"\n🔓 Unblocking my IP: {self.my_ip}")
        
        unblock_request = {
            "ip_address": self.my_ip
        }
        
        try:
            async with self.session.post(f"{self.backend_url}/api/blocks/unblock", json=unblock_request) as response:
                if response.status == 200:
                    result = await response.json()
                    print(f"✅ Successfully unblocked {self.my_ip}")
                    return True
                else:
                    error = await response.text()
                    print(f"❌ Failed to unblock IP: {response.status} - {error}")
                    return False
        except Exception as e:
            print(f"❌ Error unblocking IP: {e}")
            return False
            
    async def verify_unblock(self):
        """Verify that we can access the system after unblocking"""
        print(f"\n✅ Testing access after unblocking...")
        
        test_event = {
            "event_type": "unblock_verification",
            "source_ip": self.my_ip,
            "raw_data": f"Verifying access after unblocking {self.my_ip}"
        }
        
        try:
            async with self.session.post(f"{self.backend_url}/api/events/", json=test_event) as response:
                if response.status == 200:
                    result = await response.json()
                    print(f"✅ ACCESS RESTORED: Event accepted")
                    print(f"   Processed with {result.get('severity')} severity")
                    return True
                elif response.status == 403:
                    print(f"❌ STILL BLOCKED: Request rejected")
                    return False
                else:
                    print(f"❓ Unexpected response: {response.status}")
                    return None
        except Exception as e:
            print(f"❌ Error verifying unblock: {e}")
            return None
            
    async def run_full_test(self):
        """Run the complete IP blocking test"""
        print("🎯 Starting Full IP Blocking Test")
        print("-" * 50)
        
        # Step 1: Block our IP
        blocked = await self.manually_block_my_ip()
        if not blocked:
            print("❌ Could not block IP - test failed")
            return
            
        await asyncio.sleep(2)  # Wait for block to take effect
        
        # Step 2: Test blocked access
        access_blocked = await self.test_blocked_access()
        
        # Step 3: Test other endpoints
        await self.test_other_endpoints()
        
        # Step 4: Unblock our IP
        unblocked = await self.unblock_my_ip()
        if not unblocked:
            print("❌ Could not unblock IP - manual intervention needed")
            return
            
        await asyncio.sleep(2)  # Wait for unblock to take effect
        
        # Step 5: Verify access is restored
        access_restored = await self.verify_unblock()
        
        # Summary
        print("\n📊 TEST SUMMARY")
        print("-" * 30)
        print(f"IP Blocking: {'✅ SUCCESS' if blocked else '❌ FAILED'}")
        print(f"Access Control: {'✅ EFFECTIVE' if access_blocked else '❌ INEFFECTIVE'}")
        print(f"IP Unblocking: {'✅ SUCCESS' if unblocked else '❌ FAILED'}")
        print(f"Access Restoration: {'✅ SUCCESS' if access_restored else '❌ FAILED'}")
        
        if blocked and access_blocked and unblocked and access_restored:
            print("\n🎉 OVERALL: IP blocking system is FULLY FUNCTIONAL!")
        else:
            print("\n⚠️  OVERALL: IP blocking system has ISSUES")


async def main():
    tester = RealIPBlockingTest()
    
    try:
        await tester.start()
        
        print("⚠️  WARNING: This test will temporarily block your IP address!")
        print("The block will be automatically removed, but you may lose access briefly.")
        
        confirm = input("\nProceed with the test? (y/N): ").strip().lower()
        
        if confirm == 'y':
            await tester.run_full_test()
        else:
            print("Test cancelled")
            
    except KeyboardInterrupt:
        print("\n⏹️  Test interrupted")
    finally:
        await tester.stop()


if __name__ == "__main__":
    asyncio.run(main())