import asyncio
import aiohttp
import json
import logging
from datetime import datetime
from typing import Dict, Any, Optional
from config import config


class EventSender:
    """Handles sending events to the backend"""
    
    def __init__(self):
        self.session: Optional[aiohttp.ClientSession] = None
        self.logger = logging.getLogger("event_sender")
        self.event_queue = asyncio.Queue()
        self.sender_task: Optional[asyncio.Task] = None
        
    async def start(self):
        """Start the event sender"""
        self.session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=30)
        )
        
        # Start background sender task
        self.sender_task = asyncio.create_task(self._sender_worker())
        self.logger.info("Event sender started")
    
    async def stop(self):
        """Stop the event sender"""
        if self.sender_task:
            self.sender_task.cancel()
        
        if self.session:
            await self.session.close()
        
        self.logger.info("Event sender stopped")
    
    async def send_event(self, event_data: Dict[str, Any]):
        """Queue an event for sending"""
        await self.event_queue.put(event_data)
    
    async def _sender_worker(self):
        """Background worker that sends queued events"""
        while True:
            try:
                # Get event from queue
                event_data = await self.event_queue.get()
                
                # Try to send via HTTP
                success = await self._send_http_event(event_data)
                
                if not success:
                    self.logger.warning(f"Failed to send event: {event_data['event_type']}")
                
                # Mark task as done
                self.event_queue.task_done()
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                self.logger.error(f"Error in sender worker: {e}")
                await asyncio.sleep(5)
    
    async def _send_http_event(self, event_data: Dict[str, Any]) -> bool:
        """Send event via HTTP POST"""
        try:
            url = f"{config.backend_url}/api/events/"
            
            async with self.session.post(url, json=event_data) as response:
                if response.status == 200:
                    self.logger.debug(f"Event sent successfully: {event_data['event_type']}")
                    return True
                else:
                    error_text = await response.text()
                    self.logger.error(f"HTTP error {response.status}: {error_text}")
                    return False
                    
        except aiohttp.ClientError as e:
            self.logger.error(f"HTTP client error: {e}")
            return False
        except Exception as e:
            self.logger.error(f"Unexpected error sending event: {e}")
            return False