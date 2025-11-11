from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func
from typing import List, Optional
from datetime import datetime, timedelta

from database import get_db
from models import Event, BlockedIP
from schemas import EventCreate, EventResponse, StatsResponse
from services.detection_engine import DetectionEngine
from services.websocket_manager import WebSocketManager

router = APIRouter(prefix="/events", tags=["events"])


def get_client_ip(request: Request) -> str:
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

async def check_ip_blocked(ip_address: str, db: AsyncSession) -> bool:
    """Check if IP is currently blocked"""
    stmt = select(BlockedIP).where(
        BlockedIP.ip_address == ip_address,
        BlockedIP.is_active == True
    )
    result = await db.execute(stmt)
    blocked_ip = result.scalar_one_or_none()
    return blocked_ip is not None

@router.post("/", response_model=dict)
async def create_event(
    event: EventCreate,
    request: Request,
    db: AsyncSession = Depends(get_db),
    detection_engine: DetectionEngine = Depends(),
    websocket_manager: WebSocketManager = Depends()
):
    """Ingest a new security event"""
    try:
        # Check if client IP is blocked
        client_ip = get_client_ip(request)
        if await check_ip_blocked(client_ip, db):
            raise HTTPException(
                status_code=403, 
                detail={
                    "error": "Access Denied",
                    "message": f"IP address {client_ip} is blocked",
                    "code": "IP_BLOCKED"
                }
            )
        
        risk_score, severity, messages = await detection_engine.process_event(event, db)
        
        # Broadcast WebSocket messages
        if messages:
            await websocket_manager.broadcast_multiple(messages)
        
        return {
            "status": "success",
            "risk_score": risk_score,
            "severity": severity,
            "message": f"Event processed with {severity} severity"
        }
    
    except HTTPException:
        raise  # Re-raise HTTP exceptions (like IP blocked)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process event: {str(e)}")


@router.get("/", response_model=List[EventResponse])
async def get_events(
    limit: int = 100,
    offset: int = 0,
    severity: Optional[str] = None,
    source_ip: Optional[str] = None,
    event_type: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """Get events with optional filtering"""
    stmt = select(Event).order_by(desc(Event.timestamp))
    
    if severity:
        stmt = stmt.where(Event.severity == severity)
    if source_ip:
        stmt = stmt.where(Event.source_ip == source_ip)
    if event_type:
        stmt = stmt.where(Event.event_type == event_type)
    
    stmt = stmt.offset(offset).limit(limit)
    
    result = await db.execute(stmt)
    events = result.scalars().all()
    
    return events


@router.get("/stats", response_model=StatsResponse)
async def get_stats(db: AsyncSession = Depends(get_db)):
    """Get event statistics"""
    # Total events
    total_events_stmt = select(func.count(Event.id))
    total_events_result = await db.execute(total_events_stmt)
    total_events = total_events_result.scalar() or 0
    
    # Active alerts (last 24 hours, medium+ severity)
    yesterday = datetime.utcnow() - timedelta(days=1)
    active_alerts_stmt = select(func.count(Event.id)).where(
        Event.timestamp >= yesterday,
        Event.severity.in_(["medium", "high", "critical"])
    )
    active_alerts_result = await db.execute(active_alerts_stmt)
    active_alerts = active_alerts_result.scalar() or 0
    
    # Blocked IPs count
    from models import BlockedIP
    blocked_ips_stmt = select(func.count(BlockedIP.id)).where(BlockedIP.is_active == True)
    blocked_ips_result = await db.execute(blocked_ips_stmt)
    blocked_ips = blocked_ips_result.scalar() or 0
    
    # Risk distribution
    risk_dist_stmt = select(
        Event.severity,
        func.count(Event.id).label('count')
    ).where(
        Event.timestamp >= yesterday
    ).group_by(Event.severity)
    
    risk_dist_result = await db.execute(risk_dist_stmt)
    risk_distribution = {row.severity: row.count for row in risk_dist_result}
    
    # Recent events
    recent_events_stmt = select(Event).order_by(desc(Event.timestamp)).limit(10)
    recent_events_result = await db.execute(recent_events_stmt)
    recent_events = recent_events_result.scalars().all()
    
    return StatsResponse(
        total_events=total_events,
        active_alerts=active_alerts,
        blocked_ips=blocked_ips,
        risk_distribution=risk_distribution,
        recent_events=recent_events
    )


@router.get("/{event_id}", response_model=EventResponse)
async def get_event(event_id: int, db: AsyncSession = Depends(get_db)):
    """Get specific event by ID"""
    stmt = select(Event).where(Event.id == event_id)
    result = await db.execute(stmt)
    event = result.scalar_one_or_none()
    
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    return event