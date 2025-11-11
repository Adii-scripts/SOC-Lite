from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, update
from typing import List
from datetime import datetime, timedelta

from database import get_db
from models import BlockedIP
from schemas import BlockedIPResponse, BlockIPRequest, UnblockIPRequest, WebSocketMessage
from services.websocket_manager import WebSocketManager
from services.redis_service import RedisService

router = APIRouter(prefix="/blocks", tags=["blocks"])


@router.get("/", response_model=List[BlockedIPResponse])
async def get_blocked_ips(
    limit: int = 100,
    offset: int = 0,
    active_only: bool = True,
    db: AsyncSession = Depends(get_db)
):
    """Get blocked IPs"""
    stmt = select(BlockedIP).order_by(desc(BlockedIP.blocked_at))
    
    if active_only:
        stmt = stmt.where(BlockedIP.is_active == True)
    
    stmt = stmt.offset(offset).limit(limit)
    
    result = await db.execute(stmt)
    blocked_ips = result.scalars().all()
    
    return blocked_ips


@router.post("/", response_model=dict)
async def block_ip(
    block_request: BlockIPRequest,
    db: AsyncSession = Depends(get_db),
    websocket_manager: WebSocketManager = Depends(),
    redis_service: RedisService = Depends()
):
    """Manually block an IP address"""
    # Check if already blocked
    stmt = select(BlockedIP).where(
        BlockedIP.ip_address == block_request.ip_address,
        BlockedIP.is_active == True
    )
    result = await db.execute(stmt)
    existing_block = result.scalar_one_or_none()
    
    if existing_block:
        raise HTTPException(status_code=400, detail="IP is already blocked")
    
    # Create block record
    unblock_at = None
    is_permanent = block_request.duration_minutes is None
    
    if block_request.duration_minutes:
        unblock_at = datetime.utcnow() + timedelta(minutes=block_request.duration_minutes)
    
    blocked_ip = BlockedIP(
        ip_address=block_request.ip_address,
        reason=block_request.reason,
        risk_score=0,  # Manual blocks don't have risk scores
        unblock_at=unblock_at,
        is_permanent=is_permanent,
        blocked_by="manual"
    )
    
    db.add(blocked_ip)
    await db.commit()
    
    # Schedule auto-unblock if needed
    if unblock_at:
        await redis_service.schedule_unblock(block_request.ip_address, unblock_at)
    
    # Broadcast block message
    message = WebSocketMessage(
        type="block",
        ip=block_request.ip_address,
        severity="manual",
        message=f"IP {block_request.ip_address} manually blocked",
        timestamp=datetime.utcnow(),
        data={"block_id": blocked_ip.id, "duration": block_request.duration_minutes}
    )
    await websocket_manager.broadcast(message)
    
    return {
        "status": "success",
        "message": f"IP {block_request.ip_address} blocked successfully",
        "block_id": blocked_ip.id
    }


@router.post("/unblock", response_model=dict)
async def unblock_ip(
    unblock_request: UnblockIPRequest,
    db: AsyncSession = Depends(get_db),
    websocket_manager: WebSocketManager = Depends(),
    redis_service: RedisService = Depends()
):
    """Manually unblock an IP address"""
    # Find active block
    stmt = select(BlockedIP).where(
        BlockedIP.ip_address == unblock_request.ip_address,
        BlockedIP.is_active == True
    )
    result = await db.execute(stmt)
    blocked_ip = result.scalar_one_or_none()
    
    if not blocked_ip:
        raise HTTPException(status_code=404, detail="IP is not currently blocked")
    
    # Unblock the IP
    stmt = update(BlockedIP).where(
        BlockedIP.ip_address == unblock_request.ip_address,
        BlockedIP.is_active == True
    ).values(is_active=False)
    
    await db.execute(stmt)
    await db.commit()
    
    # Cancel scheduled unblock
    await redis_service.cancel_unblock(unblock_request.ip_address)
    
    # Broadcast unblock message
    message = WebSocketMessage(
        type="unblock",
        ip=unblock_request.ip_address,
        severity="manual",
        message=f"IP {unblock_request.ip_address} manually unblocked",
        timestamp=datetime.utcnow(),
        data={"block_id": blocked_ip.id}
    )
    await websocket_manager.broadcast(message)
    
    return {
        "status": "success",
        "message": f"IP {unblock_request.ip_address} unblocked successfully"
    }


@router.get("/{ip_address}", response_model=BlockedIPResponse)
async def get_blocked_ip(ip_address: str, db: AsyncSession = Depends(get_db)):
    """Get specific blocked IP details"""
    stmt = select(BlockedIP).where(
        BlockedIP.ip_address == ip_address,
        BlockedIP.is_active == True
    )
    result = await db.execute(stmt)
    blocked_ip = result.scalar_one_or_none()
    
    if not blocked_ip:
        raise HTTPException(status_code=404, detail="IP is not currently blocked")
    
    return blocked_ip



@router.delete("/{block_id}")
async def delete_block(
    block_id: int,
    db: AsyncSession = Depends(get_db),
    websocket_manager: WebSocketManager = Depends(),
    redis_service: RedisService = Depends()
):
    """Delete/unblock an IP by block ID"""
    stmt = select(BlockedIP).where(BlockedIP.id == block_id)
    result = await db.execute(stmt)
    blocked_ip = result.scalar_one_or_none()
    
    if not blocked_ip:
        raise HTTPException(status_code=404, detail="Block not found")
    
    ip_address = blocked_ip.ip_address
    
    # Mark as inactive instead of deleting
    stmt = update(BlockedIP).where(BlockedIP.id == block_id).values(is_active=False)
    await db.execute(stmt)
    await db.commit()
    
    # Cancel scheduled unblock
    await redis_service.cancel_unblock(ip_address)
    
    # Broadcast unblock message
    message = WebSocketMessage(
        type="unblock",
        ip=ip_address,
        severity="manual",
        message=f"IP {ip_address} unblocked",
        timestamp=datetime.utcnow(),
        data={"block_id": block_id}
    )
    await websocket_manager.broadcast(message)
    
    return {"status": "success", "message": f"IP {ip_address} unblocked successfully"}
