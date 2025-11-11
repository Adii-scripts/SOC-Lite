#!/usr/bin/env python3
"""
Attack Demo Script - Perform various attacks to test SOC detection
"""
import subprocess
import time
import requests
import socket
import threading
from concurrent.futures import ThreadPoolExecutor

def port_scan_attack(target="127.0.0.1"):
    """Perform a port scan that will be detected"""
    print(f"🎯 Launching port scan attack against {target}")
    
    # Scan common ports rapidly
    ports = [21, 22, 23, 25, 53, 80, 135, 139, 443, 445, 993, 995, 3389, 5432, 6379, 8000, 8080]
    
    def scan_port(port):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(0.1)
            result = sock.connect_ex((target, port))
            sock.close()
            if result == 0:
                print(f"   Port {port}: OPEN")
            return result == 0
        except:
            return False
    
    # Rapid port scanning
    with ThreadPoolExecutor(max_workers=10) as executor:
        results = list(executor.map(scan_port, ports))
    
    print(f"✅ Port scan complete - scanned {len(ports)} ports")
    return results

def connection_flood_attack(target="127.0.0.1", port=8000):
    """Perform connection flooding"""
    print(f"🌊 Launching connection flood against {target}:{port}")
    
    def make_connection():
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            sock.connect((target, port))
            time.sleep(0.1)
            sock.close()
        except:
            pass
    
    # Create many rapid connections
    threads = []
    for i in range(25):
        thread = threading.Thread(target=make_connection)
        threads.append(thread)
        thread.start()
    
    for thread in threads:
        thread.join()
    
    print("✅ Connection flood complete")

def nmap_scan_attack(target="127.0.0.1"):
    """Launch actual nmap scan"""
    print(f"🔍 Launching nmap scan against {target}")
    
    try:
        # SYN scan
        result = subprocess.run(['nmap', '-sS', '-F', target], 
                              capture_output=True, text=True, timeout=30)
        print("✅ Nmap SYN scan complete")
        
        # Service detection
        result = subprocess.run(['nmap', '-sV', '-p', '80,443,8000', target], 
                              capture_output=True, text=True, timeout=30)
        print("✅ Nmap service detection complete")
        
    except subprocess.TimeoutExpired:
        print("⏰ Nmap scan timed out (this is normal)")
    except FileNotFoundError:
        print("❌ nmap not found - install with: brew install nmap")
    except Exception as e:
        print(f"❌ Nmap scan failed: {e}")

def web_attack_simulation():
    """Simulate web-based attacks"""
    print("🌐 Launching web attack simulation")
    
    base_url = "http://localhost:8000"
    
    # SQL injection attempts
    sql_payloads = [
        "' OR '1'='1",
        "'; DROP TABLE users; --",
        "' UNION SELECT * FROM users --"
    ]
    
    for payload in sql_payloads:
        try:
            requests.get(f"{base_url}/api/events?search={payload}", timeout=2)
        except:
            pass
    
    # XSS attempts
    xss_payloads = [
        "<script>alert('xss')</script>",
        "javascript:alert('xss')",
        "<img src=x onerror=alert('xss')>"
    ]
    
    for payload in xss_payloads:
        try:
            requests.post(f"{base_url}/api/events", 
                         json={"event_type": payload}, timeout=2)
        except:
            pass
    
    print("✅ Web attack simulation complete")

def brute_force_simulation():
    """Simulate brute force login attempts"""
    print("🔐 Launching brute force simulation")
    
    passwords = ["admin", "password", "123456", "admin123", "root", "test"]
    
    for password in passwords:
        try:
            requests.post("http://localhost:8000/api/login", 
                         json={"username": "admin", "password": password}, 
                         timeout=2)
            time.sleep(0.5)
        except:
            pass
    
    print("✅ Brute force simulation complete")

def main():
    print("🚨 SOC LITE ATTACK DEMONSTRATION")
    print("=" * 50)
    print("This script will perform various attacks that should be detected by the SOC system")
    print("Monitor the dashboard at http://localhost:3000 to see real-time detection")
    print()
    
    attacks = [
        ("Port Scan Attack", lambda: port_scan_attack()),
        ("Connection Flood", lambda: connection_flood_attack()),
        ("Nmap Scan", lambda: nmap_scan_attack()),
        ("Web Attacks", lambda: web_attack_simulation()),
        ("Brute Force", lambda: brute_force_simulation())
    ]
    
    for name, attack_func in attacks:
        print(f"\n🎯 Starting: {name}")
        print("-" * 30)
        try:
            attack_func()
            print(f"✅ {name} completed")
        except Exception as e:
            print(f"❌ {name} failed: {e}")
        
        print("⏳ Waiting 3 seconds before next attack...")
        time.sleep(3)
    
    print("\n🎉 All attacks completed!")
    print("Check the SOC dashboard to see the detected threats!")

if __name__ == "__main__":
    main()