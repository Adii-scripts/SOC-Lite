#!/usr/bin/env python3
"""
IP Blocking Verification Tool
Comprehensive tool to check if IPs are actually blocked in the SOC system
"""

import asyncio
import aiohttp
import json
import time
from datetime import datetime
import argparse


class IPBlockChecker:
    def __init__(self, backend_url="http://localhost:8000"):
        self.backend_url = backend_url
        self.session = None
        
    async def start(self):
        """Start the checker"""
        self.session = aiohttp.ClientSession()
        print("🔍 SOC Lite IP Blocking Verification Tool")
        print("=" * 50)
        print(f"📡 Backend URL: {self.backend_url}")
        print()
        
    async def stop(self):
        """Stop the checker"""
        if self.session:
            await self.session.close()
            
    async def check_ip_status(self, ip_address):
        """Check if a specific IP is blocked"""
        try:
            # Method 1: Check via blocks API
            async with self.session.get(f"{self.backend_url}/api/blocks/{ip_address}") as response:
                if response.status == 200:
                    block_info = await response.json()
                    return True, block_info
                elif response.status == 404:
                    return False, None
                else:
                    print(f"❌ Error checking IP {ip_address}: {response.status}")
                    return None, None
                    
        except Exception as e:
            print(f"❌ Error checking IP {ip_address}: {e}")
            return None, None
            
    async def get_all_blocked_ips(self):
        """Get all currently blocked IPs"""
        try:
            async with self.session.get(f"{self.backend_url}/api/blocks/?active_only=true") as response:
                if response.status == 200:
                    blocks = await response.json()
                    return blocks
                else:
                    print(f"❌ Error fetching blocked IPs: {response.status}")
                    return []
                    
        except Exception as e:
            print(f"❌ Error fetching blocked IPs: {e}")
            return []
            
    async def test_blocked_ip_access(self, ip_address):
        """Test if a blocked IP can still send events (should be rejected)"""
        print(f"🧪 Testing blocked IP access for {ip_address}...")
        
        # Try to send an event from the blocked IP
        test_event = {
            "event_type": "test_blocked_access",
            "source_ip": ip_address,
            "raw_data": f"Testing if blocked IP {ip_address} can still send events"
        }
        
        try:
            async with self.session.post(f"{self.backend_url}/api/events/", json=test_event) as response:
                if response.status == 200:
                    result = await response.json()
                    print(f"   ⚠️  WARNING: Blocked IP {ip_address} can still send events!")
                    print(f"   📊 Event processed with {result.get('severity', 'unknown')} severity")
                    return False  # Blocking not effective
                elif response.status == 403:
                    print(f"   ✅ GOOD: Blocked IP {ip_address} is properly rejected (403 Forbidden)")
                    return True  # Blocking is effective
                else:
                    print(f"   ❓ Unexpected response: {response.status}")
                    return None
                    
        except Exception as e:
            print(f"   ❌ Error testing blocked IP access: {e}")
            return None
            
    async def simulate_block_bypass_attempt(self, blocked_ip):
        """Simulate various bypass attempts"""
        print(f"🔬 Testing block bypass attempts for {blocked_ip}...")
        
        bypass_tests = [
            # Test 1: Direct event submission
            {
                "name": "Direct Event Submission",
                "event": {
                    "event_type": "bypass_attempt",
                    "source_ip": blocked_ip,
                    "raw_data": "Attempting to bypass block with direct event"
                }
            },
            # Test 2: Different event type
            {
                "name": "Different Event Type",
                "event": {
                    "event_type": "successful_login",
                    "source_ip": blocked_ip,
                    "username": "admin",
                    "raw_data": "Attempting bypass with different event type"
                }
            },
            # Test 3: Spoofed source
            {
                "name": "Process Execution",
                "event": {
                    "event_type": "process_execution",
                    "source_ip": blocked_ip,
                    "process_name": "cmd.exe",
                    "raw_data": "Testing process execution from blocked IP"
                }
            }
        ]
        
        results = []
        for test in bypass_tests:
            print(f"   Testing: {test['name']}")
            
            try:
                async with self.session.post(f"{self.backend_url}/api/events/", json=test['event']) as response:
                    if response.status == 200:
                        result = await response.json()
                        print(f"      ⚠️  BYPASS SUCCESSFUL - Event accepted!")
                        results.append({"test": test['name'], "bypassed": True, "response": result})
                    elif response.status == 403:
                        print(f"      ✅ BLOCKED - Event rejected")
                        results.append({"test": test['name'], "bypassed": False})
                    else:
                        print(f"      ❓ Unexpected response: {response.status}")
                        results.append({"test": test['name'], "bypassed": None, "status": response.status})
                        
            except Exception as e:
                print(f"      ❌ Error: {e}")
                results.append({"test": test['name'], "bypassed": None, "error": str(e)})
                
            await asyncio.sleep(0.5)  # Small delay between tests
            
        return results
        
    async def verify_block_effectiveness(self, ip_address):
        """Comprehensive verification of IP block effectiveness"""
        print(f"🎯 Comprehensive Block Verification for {ip_address}")
        print("-" * 60)
        
        # Step 1: Check if IP is in blocked list
        is_blocked, block_info = await self.check_ip_status(ip_address)
        
        if is_blocked is None:
            print("❌ Could not determine block status")
            return
        elif not is_blocked:
            print(f"ℹ️  IP {ip_address} is NOT currently blocked")
            return
        else:
            print(f"✅ IP {ip_address} is BLOCKED in database")
            print(f"   📅 Blocked at: {block_info['blocked_at']}")
            print(f"   📝 Reason: {block_info['reason']}")
            print(f"   ⏰ Permanent: {block_info['is_permanent']}")
            if not block_info['is_permanent'] and block_info['unblock_at']:
                print(f"   🕐 Unblock at: {block_info['unblock_at']}")
            print()
            
        # Step 2: Test if blocked IP can still send events
        access_blocked = await self.test_blocked_ip_access(ip_address)
        print()
        
        # Step 3: Test bypass attempts
        bypass_results = await self.simulate_block_bypass_attempt(ip_address)
        print()
        
        # Step 4: Summary
        print("📊 VERIFICATION SUMMARY")
        print("-" * 30)
        print(f"Database Status: {'✅ BLOCKED' if is_blocked else '❌ NOT BLOCKED'}")
        
        if access_blocked is True:
            print("Access Control: ✅ EFFECTIVE")
        elif access_blocked is False:
            print("Access Control: ❌ INEFFECTIVE")
        else:
            print("Access Control: ❓ UNKNOWN")
            
        bypassed_count = sum(1 for r in bypass_results if r.get('bypassed') is True)
        total_tests = len(bypass_results)
        
        if bypassed_count == 0:
            print(f"Bypass Tests: ✅ ALL BLOCKED ({total_tests}/{total_tests})")
        else:
            print(f"Bypass Tests: ⚠️  {bypassed_count}/{total_tests} BYPASSED")
            
        print()
        
        # Overall assessment
        if is_blocked and access_blocked and bypassed_count == 0:
            print("🎉 OVERALL: IP blocking is FULLY EFFECTIVE")
        elif is_blocked and (access_blocked is False or bypassed_count > 0):
            print("⚠️  OVERALL: IP is blocked but ENFORCEMENT HAS ISSUES")
        else:
            print("❌ OVERALL: IP blocking is NOT EFFECTIVE")
            
    async def show_all_blocked_ips(self):
        """Show all currently blocked IPs with details"""
        print("🚫 Currently Blocked IPs")
        print("-" * 50)
        
        blocks = await self.get_all_blocked_ips()
        
        if not blocks:
            print("   No IPs are currently blocked")
            return
            
        print(f"Found {len(blocks)} blocked IP(s):")
        print()
        print("IP Address       | Status    | Blocked At | Reason")
        print("-" * 70)
        
        for block in blocks:
            ip = block['ip_address']
            status = "PERMANENT" if block['is_permanent'] else "TEMPORARY"
            blocked_at = datetime.fromisoformat(block['blocked_at'].replace('Z', '+00:00'))
            time_str = blocked_at.strftime('%H:%M:%S')
            reason = block['reason'][:30] + "..." if len(block['reason']) > 30 else block['reason']
            
            print(f"{ip:16s} | {status:9s} | {time_str:10s} | {reason}")
            
    async def interactive_mode(self):
        """Interactive mode for checking IPs"""
        while True:
            print("\n🔍 IP Block Verification Options:")
            print("1. Check specific IP")
            print("2. Show all blocked IPs")
            print("3. Comprehensive verification test")
            print("4. Test our attack IP (192.168.1.100)")
            print("5. Exit")
            
            choice = input("\nSelect option (1-5): ").strip()
            
            if choice == "1":
                ip = input("Enter IP address to check: ").strip()
                if ip:
                    is_blocked, block_info = await self.check_ip_status(ip)
                    if is_blocked:
                        print(f"✅ {ip} is BLOCKED")
                        print(f"   Reason: {block_info['reason']}")
                        print(f"   Permanent: {block_info['is_permanent']}")
                    elif is_blocked is False:
                        print(f"ℹ️  {ip} is NOT blocked")
                    else:
                        print(f"❌ Could not check {ip}")
                        
            elif choice == "2":
                await self.show_all_blocked_ips()
                
            elif choice == "3":
                ip = input("Enter IP address for comprehensive test: ").strip()
                if ip:
                    await self.verify_block_effectiveness(ip)
                    
            elif choice == "4":
                await self.verify_block_effectiveness("192.168.1.100")
                
            elif choice == "5":
                break
                
            else:
                print("Invalid choice")


async def main():
    parser = argparse.ArgumentParser(description="IP Blocking Verification Tool")
    parser.add_argument("--backend", default="http://localhost:8000", help="Backend URL")
    parser.add_argument("--ip", help="Check specific IP address")
    parser.add_argument("--list", action="store_true", help="List all blocked IPs")
    parser.add_argument("--test", help="Run comprehensive test on IP")
    parser.add_argument("--interactive", action="store_true", help="Interactive mode")
    
    args = parser.parse_args()
    
    checker = IPBlockChecker(args.backend)
    
    try:
        await checker.start()
        
        if args.ip:
            is_blocked, block_info = await checker.check_ip_status(args.ip)
            if is_blocked:
                print(f"✅ {args.ip} is BLOCKED")
                print(f"   Reason: {block_info['reason']}")
            elif is_blocked is False:
                print(f"ℹ️  {args.ip} is NOT blocked")
            else:
                print(f"❌ Could not check {args.ip}")
                
        elif args.list:
            await checker.show_all_blocked_ips()
            
        elif args.test:
            await checker.verify_block_effectiveness(args.test)
            
        elif args.interactive:
            await checker.interactive_mode()
            
        else:
            # Default: show blocked IPs and test our attack IP
            await checker.show_all_blocked_ips()
            print()
            await checker.verify_block_effectiveness("192.168.1.100")
            
    except KeyboardInterrupt:
        print("\n⏹️  Verification stopped")
    finally:
        await checker.stop()


if __name__ == "__main__":
    asyncio.run(main())