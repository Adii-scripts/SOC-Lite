import asyncio
import logging
from datetime import datetime, timedelta
from collections import defaultdict, deque
from typing import Dict, Set, List, Tuple
import socket
import struct
from scapy.all import sniff, IP, TCP, UDP, ICMP
from scapy.layers.inet import Ether
import threading
import queue
import time

from monitors.base_monitor import BaseMonitor


class ProductionNetworkMonitor(BaseMonitor):
    """Production network monitoring with real packet capture"""
    
    def __init__(self, event_sender, metrics):
        super().__init__(event_sender, "network_production")
        self.metrics = metrics
        
        # Packet capture settings
        self.interfaces = ["eth0", "ens33", "enp0s3"]  # Common interface names
        self.capture_threads = []
        self.packet_queue = queue.Queue(maxsize=10000)
        
        # Connection tracking
        self.connections = defaultdict(set)  # IP -> set of ports
        self.connection_timestamps = defaultdict(deque)  # IP -> deque of timestamps
        self.failed_connections = defaultdict(int)  # IP -> count
        
        # Port scan detection
        self.port_scan_window = timedelta(seconds=30)
        self.port_scan_threshold = 15
        
        # DDoS detection
        self.ddos_window = timedelta(seconds=60)
        self.ddos_threshold = 1000  # packets per minute
        self.packet_counts = defaultdict(deque)  # IP -> deque of timestamps
        
        # Suspicious ports
        self.suspicious_ports = {
            22: "SSH", 23: "Telnet", 135: "RPC", 139: "NetBIOS",
            445: "SMB", 1433: "MSSQL", 3389: "RDP", 5432: "PostgreSQL",
            6379: "Redis", 27017: "MongoDB"
        }
        
        # Geolocation (optional)
        self.geoip_reader = None
        self._init_geoip()
        
        # Statistics
        self.stats = {
            "packets_processed": 0,
            "connections_tracked": 0,
            "port_scans_detected": 0,
            "ddos_attempts": 0
        }

    def _init_geoip(self):
        """Initialize GeoIP database if available"""
        try:
            import geoip2.database
            import geoip2.errors
            
            # Try to load GeoIP database
            geoip_paths = [
                "/usr/share/GeoIP/GeoLite2-City.mmdb",
                "/app/data/GeoLite2-City.mmdb",
                "./GeoLite2-City.mmdb"
            ]
            
            for path in geoip_paths:
                try:
                    self.geoip_reader = geoip2.database.Reader(path)
                    self.logger.info(f"✅ GeoIP database loaded from {path}")
                    break
                except FileNotFoundError:
                    continue
                    
        except ImportError:
            self.logger.warning("⚠️ GeoIP2 not available - install with: pip install geoip2")

    async def monitor_loop(self):
        """Main network monitoring loop"""
        self.logger.info("🌐 Starting production network monitoring")
        
        # Start packet capture threads for each interface
        for interface in self.interfaces:
            if self._interface_exists(interface):
                thread = threading.Thread(
                    target=self._packet_capture_worker,
                    args=(interface,),
                    daemon=True
                )
                thread.start()
                self.capture_threads.append(thread)
                self.logger.info(f"📡 Started packet capture on {interface}")
        
        # Start packet processing loop
        while self.running:
            try:
                await self._process_packet_queue()
                await self._cleanup_old_data()
                await self._update_metrics()
                await asyncio.sleep(0.1)  # Process packets frequently
                
            except Exception as e:
                self.logger.error(f"❌ Error in network monitoring: {e}")
                await asyncio.sleep(1)

    def _interface_exists(self, interface: str) -> bool:
        """Check if network interface exists"""
        try:
            import netifaces
            return interface in netifaces.interfaces()
        except ImportError:
            # Fallback: try to create a socket
            try:
                sock = socket.socket(socket.AF_PACKET, socket.SOCK_RAW)
                sock.bind((interface, 0))
                sock.close()
                return True
            except (OSError, socket.error):
                return False

    def _packet_capture_worker(self, interface: str):
        """Worker thread for packet capture"""
        try:
            self.logger.info(f"🔍 Starting packet capture on {interface}")
            
            # Use scapy for packet capture
            sniff(
                iface=interface,
                prn=self._packet_handler,
                store=False,
                stop_filter=lambda x: not self.running
            )
            
        except Exception as e:
            self.logger.error(f"❌ Packet capture error on {interface}: {e}")

    def _packet_handler(self, packet):
        """Handle captured packets"""
        try:
            if not self.running:
                return
            
            # Add packet to queue for processing
            if not self.packet_queue.full():
                self.packet_queue.put(packet)
            else:
                # Queue is full, drop packet
                self.logger.warning("⚠️ Packet queue full, dropping packets")
                
        except Exception as e:
            self.logger.error(f"❌ Packet handler error: {e}")

    async def _process_packet_queue(self):
        """Process packets from the queue"""
        processed = 0
        
        while not self.packet_queue.empty() and processed < 100:  # Process in batches
            try:
                packet = self.packet_queue.get_nowait()
                await self._analyze_packet(packet)
                processed += 1
                self.stats["packets_processed"] += 1
                
            except queue.Empty:
                break
            except Exception as e:
                self.logger.error(f"❌ Packet processing error: {e}")

    async def _analyze_packet(self, packet):
        """Analyze individual packet for threats"""
        try:
            if not packet.haslayer(IP):
                return
            
            ip_layer = packet[IP]
            src_ip = ip_layer.src
            dst_ip = ip_layer.dst
            
            # Skip local traffic
            if self._is_local_ip(src_ip) and self._is_local_ip(dst_ip):
                return
            
            # Track packet for DDoS detection
            await self._track_packet_rate(src_ip)
            
            # Analyze TCP packets
            if packet.haslayer(TCP):
                await self._analyze_tcp_packet(packet, src_ip, dst_ip)
            
            # Analyze UDP packets
            elif packet.haslayer(UDP):
                await self._analyze_udp_packet(packet, src_ip, dst_ip)
            
            # Analyze ICMP packets
            elif packet.haslayer(ICMP):
                await self._analyze_icmp_packet(packet, src_ip, dst_ip)
                
        except Exception as e:
            self.logger.error(f"❌ Packet analysis error: {e}")

    async def _analyze_tcp_packet(self, packet, src_ip: str, dst_ip: str):
        """Analyze TCP packet for suspicious activity"""
        tcp_layer = packet[TCP]
        src_port = tcp_layer.sport
        dst_port = tcp_layer.dport
        flags = tcp_layer.flags
        
        # Track connections for port scan detection
        if not self._is_local_ip(src_ip):
            await self._track_connection(src_ip, dst_port)
        
        # Detect SYN flood
        if flags & 0x02:  # SYN flag
            await self._detect_syn_flood(src_ip)
        
        # Detect connection to suspicious ports
        if dst_port in self.suspicious_ports:
            await self._handle_suspicious_port_access(src_ip, dst_port)
        
        # Detect failed connections (RST packets)
        if flags & 0x04:  # RST flag
            self.failed_connections[src_ip] += 1
            if self.failed_connections[src_ip] > 50:  # Many failed connections
                await self.send_event(
                    "connection_failures",
                    source_ip=src_ip,
                    target_ip=dst_ip,
                    port=dst_port,
                    failure_count=self.failed_connections[src_ip]
                )

    async def _analyze_udp_packet(self, packet, src_ip: str, dst_ip: str):
        """Analyze UDP packet for suspicious activity"""
        udp_layer = packet[UDP]
        dst_port = udp_layer.dport
        
        # Track UDP connections
        if not self._is_local_ip(src_ip):
            await self._track_connection(src_ip, dst_port)
        
        # Detect DNS amplification attacks
        if dst_port == 53 and len(packet) > 512:
            await self.send_event(
                "dns_amplification",
                source_ip=src_ip,
                target_ip=dst_ip,
                packet_size=len(packet)
            )

    async def _analyze_icmp_packet(self, packet, src_ip: str, dst_ip: str):
        """Analyze ICMP packet for ping floods"""
        icmp_layer = packet[ICMP]
        
        # Track ICMP packets for ping flood detection
        if icmp_layer.type == 8:  # Echo request
            await self._track_packet_rate(src_ip, packet_type="icmp")

    async def _track_connection(self, src_ip: str, port: int):
        """Track connections for port scan detection"""
        now = datetime.utcnow()
        
        # Add port to connection set
        self.connections[src_ip].add(port)
        
        # Add timestamp
        self.connection_timestamps[src_ip].append(now)
        
        # Check for port scan
        recent_connections = [
            ts for ts in self.connection_timestamps[src_ip]
            if now - ts <= self.port_scan_window
        ]
        
        unique_ports = len(self.connections[src_ip])
        
        if len(recent_connections) >= self.port_scan_threshold and unique_ports >= 10:
            # Port scan detected
            location = await self._get_geolocation(src_ip)
            
            await self.send_event(
                "port_scan",
                source_ip=src_ip,
                target_ip=self.get_local_ip(),
                port_count=unique_ports,
                connection_count=len(recent_connections),
                location=location
            )
            
            self.stats["port_scans_detected"] += 1
            
            # Reset to avoid spam
            self.connections[src_ip].clear()
            self.connection_timestamps[src_ip].clear()

    async def _track_packet_rate(self, src_ip: str, packet_type: str = "tcp"):
        """Track packet rate for DDoS detection"""
        now = datetime.utcnow()
        
        # Add timestamp
        self.packet_counts[src_ip].append(now)
        
        # Check for DDoS
        recent_packets = [
            ts for ts in self.packet_counts[src_ip]
            if now - ts <= self.ddos_window
        ]
        
        if len(recent_packets) >= self.ddos_threshold:
            location = await self._get_geolocation(src_ip)
            
            await self.send_event(
                "ddos_attempt",
                source_ip=src_ip,
                target_ip=self.get_local_ip(),
                packet_count=len(recent_packets),
                packet_type=packet_type,
                location=location
            )
            
            self.stats["ddos_attempts"] += 1
            
            # Reset counter
            self.packet_counts[src_ip].clear()

    async def _detect_syn_flood(self, src_ip: str):
        """Detect SYN flood attacks"""
        # This is a simplified detection - in production you'd track SYN/ACK ratios
        pass

    async def _handle_suspicious_port_access(self, src_ip: str, port: int):
        """Handle access to suspicious ports"""
        service_name = self.suspicious_ports.get(port, f"Port {port}")
        location = await self._get_geolocation(src_ip)
        
        await self.send_event(
            "suspicious_port_access",
            source_ip=src_ip,
            port=port,
            service=service_name,
            location=location
        )

    async def _get_geolocation(self, ip: str) -> dict:
        """Get geolocation information for IP"""
        if not self.geoip_reader:
            return {}
        
        try:
            response = self.geoip_reader.city(ip)
            return {
                "country": response.country.name,
                "city": response.city.name,
                "latitude": float(response.location.latitude) if response.location.latitude else None,
                "longitude": float(response.location.longitude) if response.location.longitude else None
            }
        except Exception:
            return {}

    def _is_local_ip(self, ip: str) -> bool:
        """Check if IP is local/private"""
        try:
            import ipaddress
            ip_obj = ipaddress.ip_address(ip)
            return ip_obj.is_private or ip_obj.is_loopback or ip_obj.is_link_local
        except ValueError:
            return True

    async def _cleanup_old_data(self):
        """Clean up old tracking data"""
        cutoff = datetime.utcnow() - timedelta(hours=1)
        
        # Clean connection timestamps
        for ip in list(self.connection_timestamps.keys()):
            self.connection_timestamps[ip] = deque([
                ts for ts in self.connection_timestamps[ip]
                if ts > cutoff
            ])
            
            if not self.connection_timestamps[ip]:
                del self.connection_timestamps[ip]
                if ip in self.connections:
                    del self.connections[ip]
        
        # Clean packet counts
        for ip in list(self.packet_counts.keys()):
            self.packet_counts[ip] = deque([
                ts for ts in self.packet_counts[ip]
                if ts > cutoff
            ])
            
            if not self.packet_counts[ip]:
                del self.packet_counts[ip]
        
        # Clean failed connections
        for ip in list(self.failed_connections.keys()):
            if self.failed_connections[ip] > 0:
                self.failed_connections[ip] = max(0, self.failed_connections[ip] - 1)
            if self.failed_connections[ip] == 0:
                del self.failed_connections[ip]

    async def _update_metrics(self):
        """Update monitoring metrics"""
        self.stats["connections_tracked"] = len(self.connections)
        
        # Send metrics to collector
        await self.metrics.record_counter("network_packets_processed", self.stats["packets_processed"])
        await self.metrics.record_gauge("network_connections_tracked", self.stats["connections_tracked"])
        await self.metrics.record_counter("network_port_scans_detected", self.stats["port_scans_detected"])
        await self.metrics.record_counter("network_ddos_attempts", self.stats["ddos_attempts"])

    async def is_healthy(self) -> bool:
        """Check if monitor is healthy"""
        # Check if capture threads are alive
        alive_threads = sum(1 for thread in self.capture_threads if thread.is_alive())
        return alive_threads > 0 and self.running

    async def stop(self):
        """Stop network monitoring"""
        await super().stop()
        
        # Stop packet capture
        for thread in self.capture_threads:
            if thread.is_alive():
                thread.join(timeout=5)
        
        # Close GeoIP reader
        if self.geoip_reader:
            self.geoip_reader.close()
        
        self.logger.info("🛑 Production network monitoring stopped")