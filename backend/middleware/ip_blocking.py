"""
IP Blocking Middleware
Enforces IP blocks by rejecting requests from blocked IPs
"""

from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from models import BlockedIP
from database import AsyncSessionLocal
import logging

logger = logging.getLogger(__name__)


class IPBlockingMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            request = Request(scope, receive)
            
            # Get client IP
            client_ip = self.get_client_ip(request)
            
            # Check if IP is blocked (only for event submission endpoints)
            if self.should_check_blocking(request.url.path):
                is_blocked = await self.is_ip_blocked(client_ip)
                
                if is_blocked:
                    logger.warning(f"Blocked IP {client_ip} attempted to access {request.url.path}")
                    
                    response = JSONResponse(
                        status_code=403,
                        content={
                            "error": "Access Denied",
                            "message": f"IP address {client_ip} is blocked",
                            "code": "IP_BLOCKED"
                        }
                    )
                    await response(scope, receive, send)
                    return

        await self.app(scope, receive, send)

    def get_client_ip(self, request: Request) -> str:
        """Extract client IP from request"""
        # Check for forwarded headers first (for reverse proxies)
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
        
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip
        
        # Fall back to direct connection IP
        if hasattr(request.client, 'host'):
            return request.client.host
        
        return "unknown"

    def should_check_blocking(self, path: str) -> bool:
        """Determine if we should check IP blocking for this path"""
        # Only block event submission and sensitive endpoints
        blocked_paths = [
            "/api/events/",
            "/api/events",
        ]
        
        # Don't block health checks, documentation, etc.
        allowed_paths = [
            "/health",
            "/docs",
            "/openapi.json",
            "/api/blocks/",  # Allow checking block status
        ]
        
        # Allow if it's an allowed path
        for allowed in allowed_paths:
            if path.startswith(allowed):
                return False
        
        # Block if it's a blocked path
        for blocked in blocked_paths:
            if path.startswith(blocked):
                return True
        
        return False

    async def is_ip_blocked(self, ip_address: str) -> bool:
        """Check if IP is currently blocked"""
        try:
            async with AsyncSessionLocal() as db:
                stmt = select(BlockedIP).where(
                    BlockedIP.ip_address == ip_address,
                    BlockedIP.is_active == True
                )
                result = await db.execute(stmt)
                blocked_ip = result.scalar_one_or_none()
                
                return blocked_ip is not None
                
        except Exception as e:
            logger.error(f"Error checking IP block status for {ip_address}: {e}")
            return False  # Fail open - don't block on errors