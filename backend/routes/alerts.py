from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, update
from typing import List, Optional

from database import get_db
from models import Alert
from schemas import AlertResponse

router = APIRouter(prefix="/alerts", tags=["alerts"])


@router.get("/", response_model=List[AlertResponse])
async def get_alerts(
    limit: int = 100,
    offset: int = 0,
    severity: Optional[str] = None,
    acknowledged: Optional[bool] = None,
    db: AsyncSession = Depends(get_db)
):
    """Get alerts with optional filtering"""
    stmt = select(Alert).order_by(desc(Alert.timestamp))
    
    if severity:
        stmt = stmt.where(Alert.severity == severity)
    if acknowledged is not None:
        stmt = stmt.where(Alert.acknowledged == acknowledged)
    
    stmt = stmt.offset(offset).limit(limit)
    
    result = await db.execute(stmt)
    alerts = result.scalars().all()
    
    return alerts


@router.get("/{alert_id}", response_model=AlertResponse)
async def get_alert(alert_id: int, db: AsyncSession = Depends(get_db)):
    """Get specific alert by ID"""
    stmt = select(Alert).where(Alert.id == alert_id)
    result = await db.execute(stmt)
    alert = result.scalar_one_or_none()
    
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    return alert


@router.patch("/{alert_id}/acknowledge")
async def acknowledge_alert(alert_id: int, db: AsyncSession = Depends(get_db)):
    """Acknowledge an alert"""
    stmt = update(Alert).where(Alert.id == alert_id).values(acknowledged=True)
    result = await db.execute(stmt)
    
    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    await db.commit()
    
    return {"status": "success", "message": "Alert acknowledged"}


@router.patch("/{alert_id}/unacknowledge")
async def unacknowledge_alert(alert_id: int, db: AsyncSession = Depends(get_db)):
    """Unacknowledge an alert"""
    stmt = update(Alert).where(Alert.id == alert_id).values(acknowledged=False)
    result = await db.execute(stmt)
    
    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    await db.commit()
    
    return {"status": "success", "message": "Alert unacknowledged"}


@router.delete("/{alert_id}")
async def delete_alert(alert_id: int, db: AsyncSession = Depends(get_db)):
    """Delete an alert"""
    stmt = select(Alert).where(Alert.id == alert_id)
    result = await db.execute(stmt)
    alert = result.scalar_one_or_none()
    
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    await db.delete(alert)
    await db.commit()
    
    return {"status": "success", "message": "Alert deleted"}
