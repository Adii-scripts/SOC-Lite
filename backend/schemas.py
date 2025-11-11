from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List


class EventCreate(BaseModel):
    event_type: str = Field(..., description="Type of security event")
    source_ip: str = Field(..., description="Source IP address")
    target_ip: Optional[str] = None
    username: Optional[str] = None
    process_name: Optional[str] = None
    command_line: Optional[str] = None
    port: Optional[int] = None
    raw_data: Optional[str] = None


class EventResponse(BaseModel):
    id: int
    event_type: str
    source_ip: str
    target_ip: Optional[str]
    username: Optional[str]
    process_name: Optional[str]
    command_line: Optional[str]
    port: Optional[int]
    risk_score: int
    severity: str
    timestamp: datetime
    raw_data: Optional[str]

    class Config:
        from_attributes = True


class AlertResponse(BaseModel):
    id: int
    event_id: int
    alert_type: str
    source_ip: str
    severity: str
    risk_score: int
    message: str
    acknowledged: bool
    timestamp: datetime

    class Config:
        from_attributes = True


class BlockedIPResponse(BaseModel):
    id: int
    ip_address: str
    reason: str
    risk_score: int
    blocked_at: datetime
    unblock_at: Optional[datetime]
    is_permanent: bool
    is_active: bool
    blocked_by: str

    class Config:
        from_attributes = True


class BlockIPRequest(BaseModel):
    ip_address: str
    reason: str
    duration_minutes: Optional[int] = None  # None for permanent


class UnblockIPRequest(BaseModel):
    ip_address: str


class WebSocketMessage(BaseModel):
    type: str  # alert, block, unblock, event
    ip: Optional[str] = None
    severity: Optional[str] = None
    message: str
    timestamp: datetime
    data: Optional[dict] = None


class StatsResponse(BaseModel):
    total_events: int
    active_alerts: int
    blocked_ips: int
    risk_distribution: dict
    recent_events: List[EventResponse]