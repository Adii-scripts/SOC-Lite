from sqlalchemy import Column, Integer, String, DateTime, Boolean, Float, Text, Index
from sqlalchemy.sql import func
from database import Base
from datetime import datetime


class Event(Base):
    __tablename__ = "events"
    
    id = Column(Integer, primary_key=True, index=True)
    event_type = Column(String(50), nullable=False, index=True)
    source_ip = Column(String(45), nullable=False, index=True)
    target_ip = Column(String(45), nullable=True)
    username = Column(String(100), nullable=True)
    process_name = Column(String(200), nullable=True)
    command_line = Column(Text, nullable=True)
    port = Column(Integer, nullable=True)
    risk_score = Column(Integer, default=0, index=True)
    severity = Column(String(20), default="low", index=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    raw_data = Column(Text, nullable=True)
    
    __table_args__ = (
        Index('idx_events_timestamp_severity', 'timestamp', 'severity'),
        Index('idx_events_source_ip_timestamp', 'source_ip', 'timestamp'),
    )


class Alert(Base):
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, nullable=False, index=True)
    alert_type = Column(String(50), nullable=False)
    source_ip = Column(String(45), nullable=False, index=True)
    severity = Column(String(20), nullable=False, index=True)
    risk_score = Column(Integer, nullable=False)
    message = Column(Text, nullable=False)
    acknowledged = Column(Boolean, default=False, index=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    __table_args__ = (
        Index('idx_alerts_severity_timestamp', 'severity', 'timestamp'),
    )


class BlockedIP(Base):
    __tablename__ = "blocked_ips"
    
    id = Column(Integer, primary_key=True, index=True)
    ip_address = Column(String(45), nullable=False, unique=True, index=True)
    reason = Column(String(200), nullable=False)
    risk_score = Column(Integer, nullable=False)
    blocked_at = Column(DateTime(timezone=True), server_default=func.now())
    unblock_at = Column(DateTime(timezone=True), nullable=True, index=True)
    is_permanent = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True, index=True)
    blocked_by = Column(String(50), default="system")  # system or manual
    
    __table_args__ = (
        Index('idx_blocked_ips_active_unblock', 'is_active', 'unblock_at'),
    )