import redis.asyncio as redis
import asyncio
import json
from datetime import datetime, timedelta
from typing import Optional
import os
import logging

logger = logging.getLogger(__name__)


class RedisService:
    def __init__(self):
        self.redis_url = os.getenv("REDIS_URL", "redis://localhost:6379")
        self.redis_client: Optional[redis.Redis] = None
        self.scheduler_task: Optional[asyncio.Task] = None

    async def connect(self):
        """Connect to Redis"""
        if not self.redis_client:
            self.redis_client = redis.from_url(self.redis_url, decode_responses=True)
            try:
                await self.redis_client.ping()
                logger.info("Connected to Redis")
            except Exception as e:
                logger.error(f"Failed to connect to Redis: {e}")
                raise

    async def close(self):
        """Close Redis connection"""
        if self.scheduler_task:
            self.scheduler_task.cancel()
        
        if self.redis_client:
            await self.redis_client.close()

    async def publish_message(self, channel: str, message: dict):
        """Publish message to Redis channel"""
        if not self.redis_client:
            await self.connect()
        
        try:
            await self.redis_client.publish(channel, json.dumps(message))
        except Exception as e:
            logger.error(f"Failed to publish message: {e}")

    async def schedule_unblock(self, ip_address: str, unblock_time: datetime):
        """Schedule IP unblock"""
        if not self.redis_client:
            await self.connect()
        
        try:
            # Store unblock schedule
            key = f"unblock:{ip_address}"
            await self.redis_client.set(key, unblock_time.isoformat(), ex=3600)  # Expire in 1 hour
            logger.info(f"Scheduled unblock for {ip_address} at {unblock_time}")
        except Exception as e:
            logger.error(f"Failed to schedule unblock: {e}")

    async def cancel_unblock(self, ip_address: str):
        """Cancel scheduled unblock"""
        if not self.redis_client:
            await self.connect()
        
        try:
            key = f"unblock:{ip_address}"
            await self.redis_client.delete(key)
            logger.info(f"Cancelled unblock schedule for {ip_address}")
        except Exception as e:
            logger.error(f"Failed to cancel unblock: {e}")

    async def get_scheduled_unblocks(self):
        """Get all scheduled unblocks"""
        if not self.redis_client:
            await self.connect()
        
        try:
            keys = await self.redis_client.keys("unblock:*")
            unblocks = {}
            
            for key in keys:
                ip_address = key.replace("unblock:", "")
                unblock_time_str = await self.redis_client.get(key)
                if unblock_time_str:
                    unblock_time = datetime.fromisoformat(unblock_time_str)
                    unblocks[ip_address] = unblock_time
            
            return unblocks
        except Exception as e:
            logger.error(f"Failed to get scheduled unblocks: {e}")
            return {}

    async def start_auto_unblock_scheduler(self):
        """Start the auto-unblock scheduler"""
        if self.scheduler_task:
            return
        
        self.scheduler_task = asyncio.create_task(self._auto_unblock_worker())
        logger.info("Started auto-unblock scheduler")

    async def _auto_unblock_worker(self):
        """Background worker for auto-unblocking IPs"""
        from database import AsyncSessionLocal
        from models import BlockedIP
        from sqlalchemy import select, update
        
        while True:
            try:
                await asyncio.sleep(10)  # Check every 10 seconds
                
                current_time = datetime.utcnow()
                scheduled_unblocks = await self.get_scheduled_unblocks()
                
                for ip_address, unblock_time in scheduled_unblocks.items():
                    if current_time >= unblock_time:
                        # Unblock the IP
                        async with AsyncSessionLocal() as db:
                            stmt = update(BlockedIP).where(
                                BlockedIP.ip_address == ip_address,
                                BlockedIP.is_active == True
                            ).values(is_active=False)
                            
                            await db.execute(stmt)
                            await db.commit()
                        
                        # Remove from schedule
                        await self.cancel_unblock(ip_address)
                        
                        # Publish unblock message
                        await self.publish_message("unblock", {
                            "ip_address": ip_address,
                            "timestamp": current_time.isoformat(),
                            "reason": "auto_unblock"
                        })
                        
                        logger.info(f"Auto-unblocked IP: {ip_address}")
                
            except Exception as e:
                logger.error(f"Error in auto-unblock worker: {e}")
                await asyncio.sleep(30)  # Wait longer on error