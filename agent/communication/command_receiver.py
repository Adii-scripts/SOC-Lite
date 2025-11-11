import asyncio
import json
import logging
import platform
import subprocess
from typing import Dict, Any, Optional
import websockets
from config import config


class CommandReceiver:
    """Handles receiving and executing commands from the backend"""
    
    def __init__(self):
        self.websocket: Optional[websockets.WebSocketClientProtocol] = None
        self.logger = logging.getLogger("command_receiver")
        self.receiver_task: Optional[asyncio.Task] = None
        self.system = platform.system()
        
    async def start(self):
        """Start the command receiver"""
        self.receiver_task = asyncio.create_task(self._receiver_worker())
        self.logger.info("Command receiver started")
    
    async def stop(self):
        """Stop the command receiver"""
        if self.receiver_task:
            self.receiver_task.cancel()
        
        if self.websocket:
            await self.websocket.close()
        
        self.logger.info("Command receiver stopped")
    
    async def _receiver_worker(self):
        """Background worker that receives commands"""
        while True:
            try:
                await self._connect_websocket()
                
                if self.websocket:
                    async for message in self.websocket:
                        try:
                            command_data = json.loads(message)
                            await self._handle_command(command_data)
                        except json.JSONDecodeError:
                            self.logger.error(f"Invalid JSON received: {message}")
                        except Exception as e:
                            self.logger.error(f"Error handling command: {e}")
                
            except websockets.exceptions.ConnectionClosed:
                self.logger.warning("WebSocket connection closed, reconnecting...")
                await asyncio.sleep(5)
            except Exception as e:
                self.logger.error(f"WebSocket error: {e}")
                await asyncio.sleep(10)
    
    async def _connect_websocket(self):
        """Connect to WebSocket"""
        try:
            self.websocket = await websockets.connect(
                config.websocket_url,
                ping_interval=30,
                ping_timeout=10
            )
            self.logger.info("WebSocket connected")
        except Exception as e:
            self.logger.error(f"Failed to connect WebSocket: {e}")
            self.websocket = None
    
    async def _handle_command(self, command_data: Dict[str, Any]):
        """Handle received command"""
        command_type = command_data.get("type")
        
        if command_type == "block_ip":
            await self._block_ip(command_data.get("ip_address"))
        elif command_type == "unblock_ip":
            await self._unblock_ip(command_data.get("ip_address"))
        elif command_type == "kill_process":
            await self._kill_process(command_data.get("process_id"))
        else:
            self.logger.warning(f"Unknown command type: {command_type}")
    
    async def _block_ip(self, ip_address: str):
        """Block IP address using system firewall"""
        if not ip_address:
            return
        
        try:
            if self.system == "Windows":
                # Use Windows Firewall
                cmd = [
                    "netsh", "advfirewall", "firewall", "add", "rule",
                    f"name=SoC_Block_{ip_address}",
                    "dir=in", "action=block",
                    f"remoteip={ip_address}"
                ]
            else:
                # Use iptables
                cmd = [
                    "sudo", "iptables", "-A", "INPUT",
                    "-s", ip_address, "-j", "DROP"
                ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                self.logger.info(f"Successfully blocked IP: {ip_address}")
            else:
                self.logger.error(f"Failed to block IP {ip_address}: {result.stderr}")
                
        except subprocess.TimeoutExpired:
            self.logger.error(f"Timeout blocking IP: {ip_address}")
        except Exception as e:
            self.logger.error(f"Error blocking IP {ip_address}: {e}")
    
    async def _unblock_ip(self, ip_address: str):
        """Unblock IP address using system firewall"""
        if not ip_address:
            return
        
        try:
            if self.system == "Windows":
                # Remove Windows Firewall rule
                cmd = [
                    "netsh", "advfirewall", "firewall", "delete", "rule",
                    f"name=SoC_Block_{ip_address}"
                ]
            else:
                # Remove iptables rule
                cmd = [
                    "sudo", "iptables", "-D", "INPUT",
                    "-s", ip_address, "-j", "DROP"
                ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                self.logger.info(f"Successfully unblocked IP: {ip_address}")
            else:
                self.logger.error(f"Failed to unblock IP {ip_address}: {result.stderr}")
                
        except subprocess.TimeoutExpired:
            self.logger.error(f"Timeout unblocking IP: {ip_address}")
        except Exception as e:
            self.logger.error(f"Error unblocking IP {ip_address}: {e}")
    
    async def _kill_process(self, process_id: int):
        """Kill suspicious process"""
        if not process_id:
            return
        
        try:
            import psutil
            
            process = psutil.Process(process_id)
            process.terminate()
            
            # Wait for termination
            try:
                process.wait(timeout=10)
                self.logger.info(f"Successfully terminated process: {process_id}")
            except psutil.TimeoutExpired:
                # Force kill if terminate didn't work
                process.kill()
                self.logger.info(f"Force killed process: {process_id}")
                
        except psutil.NoSuchProcess:
            self.logger.warning(f"Process {process_id} not found")
        except psutil.AccessDenied:
            self.logger.error(f"Access denied killing process: {process_id}")
        except Exception as e:
            self.logger.error(f"Error killing process {process_id}: {e}")