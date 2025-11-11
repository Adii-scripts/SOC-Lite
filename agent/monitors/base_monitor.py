from abc import ABC, abstractmethod
import asyncio
import logging
from typing import Dict, Any
from datetime import datetime


class BaseMonitor(ABC):
    """Base class for all security monitors"""
    
    def __init__(self, event_sender, name: str):
        self.event_sender = event_sender
        self.name = name
        self.running = False
        self.logger = logging.getLogger(f"monitor.{name}")
    
    @abstractmethod
    async def monitor_loop(self):
        """Main monitoring loop - implement in subclasses"""
        pass
    
    async def start(self):
        """Start the monitor"""
        self.logger.info(f"Starting {self.name} monitor")
        self.running = True
        
        try:
            await self.monitor_loop()
        except Exception as e:
            self.logger.error(f"Error in {self.name} monitor: {e}")
        finally:
            self.running = False
    
    async def stop(self):
        """Stop the monitor"""
        self.logger.info(f"Stopping {self.name} monitor")
        self.running = False
    
    async def send_event(self, event_type: str, **kwargs):
        """Send security event to backend"""
        event_data = {
            "event_type": event_type,
            "timestamp": datetime.utcnow().isoformat(),
            **kwargs
        }
        
        await self.event_sender.send_event(event_data)
        self.logger.debug(f"Sent event: {event_type}")
    
    def get_local_ip(self) -> str:
        """Get local IP address"""
        import socket
        try:
            # Connect to a remote address to determine local IP
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                s.connect(("8.8.8.8", 80))
                return s.getsockname()[0]
        except Exception:
            return "127.0.0.1"