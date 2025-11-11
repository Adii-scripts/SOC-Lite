from datetime import datetime, timedelta
from typing import Dict, List, Tuple
import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from models import Event, Alert, BlockedIP
from schemas import EventCreate, WebSocketMessage
import logging

logger = logging.getLogger(__name__)


class DetectionEngine:
    def __init__(self):
        self.risk_thresholds = {
            "log_only": (0, 30),
            "alert": (31, 60),
            "auto_block": (61, 99),
            "critical": (100, float('inf'))
        }
        
        self.event_scores = {
            "failed_login": 20,
            "odd_hour_login": 30,
            "suspicious_process": 40,
            "port_scan": 50,
            "brute_force": 100,
            "successful_login": 5,
            "process_execution": 10,
            "network_connection": 15
        }

    async def process_event(self, event_data: EventCreate, db: AsyncSession) -> Tuple[int, str, List[WebSocketMessage]]:
        """Process event and return risk score, severity, and websocket messages"""
        messages = []
        
        # Calculate base risk score
        base_score = self.event_scores.get(event_data.event_type, 10)
        
        # Apply contextual scoring
        risk_score = await self._calculate_contextual_risk(event_data, db, base_score)
        
        # Determine severity
        severity = self._get_severity(risk_score)
        
        # Create event record
        event = Event(
            event_type=event_data.event_type,
            source_ip=event_data.source_ip,
            target_ip=event_data.target_ip,
            username=event_data.username,
            process_name=event_data.process_name,
            command_line=event_data.command_line,
            port=event_data.port,
            risk_score=risk_score,
            severity=severity,
            raw_data=event_data.raw_data
        )
        
        db.add(event)
        await db.flush()
        
        # Generate alert if needed
        if risk_score >= 31:  # Alert threshold
            alert = await self._create_alert(event, db)
            messages.append(WebSocketMessage(
                type="alert",
                ip=event_data.source_ip,
                severity=severity,
                message=f"Security alert: {event_data.event_type} from {event_data.source_ip}",
                timestamp=datetime.utcnow(),
                data={"alert_id": alert.id, "risk_score": risk_score}
            ))
        
        # Auto-block if needed
        if risk_score >= 61:  # Auto-block threshold
            block_duration = 60 if risk_score < 100 else None  # 60s for auto-block, permanent for critical
            blocked_ip = await self._block_ip(event_data.source_ip, f"Auto-block: {event_data.event_type}", risk_score, block_duration, db)
            
            messages.append(WebSocketMessage(
                type="block",
                ip=event_data.source_ip,
                severity=severity,
                message=f"IP {event_data.source_ip} auto-blocked (risk: {risk_score})",
                timestamp=datetime.utcnow(),
                data={"block_id": blocked_ip.id, "duration": block_duration}
            ))
        
        await db.commit()
        return risk_score, severity, messages

    async def _calculate_contextual_risk(self, event_data: EventCreate, db: AsyncSession, base_score: int) -> int:
        """Calculate risk score with contextual factors"""
        risk_score = base_score
        
        # Check for repeated events from same IP in last 5 minutes
        recent_threshold = datetime.utcnow() - timedelta(minutes=5)
        
        stmt = select(func.count(Event.id)).where(
            Event.source_ip == event_data.source_ip,
            Event.event_type == event_data.event_type,
            Event.timestamp >= recent_threshold
        )
        result = await db.execute(stmt)
        recent_count = result.scalar() or 0
        
        # Escalate risk for repeated events
        if recent_count >= 3:
            risk_score += 50  # Brute force pattern
        elif recent_count >= 2:
            risk_score += 25  # Suspicious pattern
        
        # Check for failed login patterns
        if event_data.event_type == "failed_login":
            stmt = select(func.count(Event.id)).where(
                Event.source_ip == event_data.source_ip,
                Event.event_type == "failed_login",
                Event.timestamp >= datetime.utcnow() - timedelta(minutes=1)
            )
            result = await db.execute(stmt)
            failed_count = result.scalar() or 0
            
            if failed_count >= 10:
                risk_score = 100  # Critical brute force
            elif failed_count >= 5:
                risk_score += 40
        
        # Check for odd-hour activity (10 PM - 6 AM)
        current_hour = datetime.utcnow().hour
        if current_hour >= 22 or current_hour <= 6:
            risk_score += 20
        
        # Check for suspicious process patterns
        if event_data.process_name and event_data.command_line:
            suspicious_flags = ["-enc", "-nop", "-w hidden", "powershell", "cmd.exe"]
            if any(flag in event_data.command_line.lower() for flag in suspicious_flags):
                risk_score += 30
        
        # Port scan detection
        if event_data.event_type == "network_connection" and event_data.port:
            stmt = select(func.count(func.distinct(Event.port))).where(
                Event.source_ip == event_data.source_ip,
                Event.event_type == "network_connection",
                Event.timestamp >= datetime.utcnow() - timedelta(seconds=30)
            )
            result = await db.execute(stmt)
            unique_ports = result.scalar() or 0
            
            if unique_ports >= 10:
                risk_score += 50  # Port scan detected
        
        return min(risk_score, 150)  # Cap at 150

    def _get_severity(self, risk_score: int) -> str:
        """Determine severity based on risk score"""
        if risk_score >= 100:
            return "critical"
        elif risk_score >= 61:
            return "high"
        elif risk_score >= 31:
            return "medium"
        else:
            return "low"

    async def _create_alert(self, event: Event, db: AsyncSession) -> Alert:
        """Create alert for high-risk events"""
        alert = Alert(
            event_id=event.id,
            alert_type=event.event_type,
            source_ip=event.source_ip,
            severity=event.severity,
            risk_score=event.risk_score,
            message=f"Security alert: {event.event_type} from {event.source_ip} (risk: {event.risk_score})"
        )
        
        db.add(alert)
        await db.flush()
        return alert

    async def _block_ip(self, ip_address: str, reason: str, risk_score: int, duration_minutes: int = None, db: AsyncSession = None) -> BlockedIP:
        """Block IP address"""
        # Check if already blocked
        stmt = select(BlockedIP).where(
            BlockedIP.ip_address == ip_address,
            BlockedIP.is_active == True
        )
        result = await db.execute(stmt)
        existing_block = result.scalar_one_or_none()
        
        if existing_block:
            return existing_block
        
        unblock_at = None
        is_permanent = duration_minutes is None
        
        if duration_minutes:
            unblock_at = datetime.utcnow() + timedelta(minutes=duration_minutes)
        
        blocked_ip = BlockedIP(
            ip_address=ip_address,
            reason=reason,
            risk_score=risk_score,
            unblock_at=unblock_at,
            is_permanent=is_permanent,
            blocked_by="system"
        )
        
        db.add(blocked_ip)
        await db.flush()
        return blocked_ip