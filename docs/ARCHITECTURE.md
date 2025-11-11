# SoC Lite Architecture

## System Overview

SoC Lite is a lightweight Security Operations Center designed for real-time threat detection and automated response. The system consists of three main components:

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │    Backend      │    │     Agent       │
│   (React)       │◄──►│   (FastAPI)     │◄──►│   (Python)      │
│                 │    │                 │    │                 │
│ • Dashboard     │    │ • REST API      │    │ • Auth Monitor  │
│ • Live Feed     │    │ • WebSocket     │    │ • Net Monitor   │
│ • Alerts        │    │ • Detection     │    │ • Proc Monitor  │
│ • Blocked IPs   │    │ • Response      │    │ • Response      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                              │
                    ┌─────────┴─────────┐
                    │                   │
            ┌───────▼────────┐  ┌───────▼────────┐
            │  PostgreSQL    │  │     Redis      │
            │   Database     │  │     Cache      │
            └────────────────┘  └────────────────┘
```

## Component Details

### Frontend (React + Vite)
- **Technology**: React 18, Vite, TailwindCSS, Framer Motion
- **Features**:
  - Real-time dashboard with cyber aesthetics
  - Live event feed with WebSocket updates
  - Alert management with acknowledgment
  - IP blocking/unblocking interface
  - Responsive design with dark/light themes

### Backend (FastAPI)
- **Technology**: FastAPI, SQLAlchemy, Redis, WebSockets
- **Core Services**:
  - **Detection Engine**: Risk scoring and threat classification
  - **WebSocket Manager**: Real-time client communication
  - **Redis Service**: Auto-unblock scheduling and caching
- **API Endpoints**:
  - `/api/events/` - Event ingestion and retrieval
  - `/api/alerts/` - Alert management
  - `/api/blocks/` - IP blocking operations
  - `/ws` - WebSocket connection

### Agent (Python)
- **Technology**: asyncio, psutil, websockets
- **Monitors**:
  - **Auth Monitor**: Failed/successful logins, brute force detection
  - **Network Monitor**: Port scans, ping floods, suspicious connections
  - **Process Monitor**: Malicious process execution, suspicious commands
- **Communication**: Bidirectional with backend via WebSocket/HTTP

### Database Schema

#### Events Table
```sql
CREATE TABLE events (
    id SERIAL PRIMARY KEY,
    event_type VARCHAR(50) NOT NULL,
    source_ip VARCHAR(45) NOT NULL,
    target_ip VARCHAR(45),
    username VARCHAR(100),
    process_name VARCHAR(200),
    command_line TEXT,
    port INTEGER,
    risk_score INTEGER DEFAULT 0,
    severity VARCHAR(20) DEFAULT 'low',
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    raw_data TEXT
);
```

#### Alerts Table
```sql
CREATE TABLE alerts (
    id SERIAL PRIMARY KEY,
    event_id INTEGER NOT NULL,
    alert_type VARCHAR(50) NOT NULL,
    source_ip VARCHAR(45) NOT NULL,
    severity VARCHAR(20) NOT NULL,
    risk_score INTEGER NOT NULL,
    message TEXT NOT NULL,
    acknowledged BOOLEAN DEFAULT FALSE,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

#### Blocked IPs Table
```sql
CREATE TABLE blocked_ips (
    id SERIAL PRIMARY KEY,
    ip_address VARCHAR(45) UNIQUE NOT NULL,
    reason VARCHAR(200) NOT NULL,
    risk_score INTEGER NOT NULL,
    blocked_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    unblock_at TIMESTAMP WITH TIME ZONE,
    is_permanent BOOLEAN DEFAULT FALSE,
    is_active BOOLEAN DEFAULT TRUE,
    blocked_by VARCHAR(50) DEFAULT 'system'
);
```

## Data Flow

### Event Processing Flow
1. **Agent Detection**: Monitor detects suspicious activity
2. **Event Transmission**: Agent sends event to backend via HTTP/WebSocket
3. **Risk Analysis**: Detection engine calculates risk score
4. **Response Decision**: System determines appropriate response
5. **Action Execution**: Auto-block, alert generation, or logging
6. **Real-time Updates**: WebSocket broadcasts to connected clients

### Risk Scoring Algorithm
```python
Base Scores:
- Failed Login: 20 points
- Odd Hour Login: 30 points
- Suspicious Process: 40 points
- Port Scan: 50 points
- Brute Force: 100 points

Contextual Multipliers:
- Repeated events from same IP: +25-50 points
- Off-hours activity: +20 points
- Suspicious command patterns: +30 points
- Multiple failed attempts: +40 points

Risk Levels:
- 0-30: Log only
- 31-60: Generate alert
- 61-99: Auto-block (60 seconds)
- 100+: Critical alert (manual unblock)
```

## Security Features

### Detection Capabilities
- **Authentication Attacks**: Brute force, credential stuffing
- **Network Attacks**: Port scans, ping floods, suspicious connections
- **Process Attacks**: Malicious PowerShell, suspicious executables
- **Behavioral Analysis**: Off-hours access, repeated failures

### Response Mechanisms
- **Automated Blocking**: Temporary IP blocks with auto-unblock
- **Manual Controls**: Dashboard-based IP management
- **Alert Generation**: Real-time notifications with severity levels
- **Process Termination**: Kill suspicious processes (agent capability)

### Real-time Communication
- **WebSocket Protocol**: Bidirectional real-time updates
- **Event Broadcasting**: Live feed updates to all connected clients
- **Connection Management**: Automatic reconnection and error handling

## Scalability Considerations

### Performance Optimizations
- **Database Indexing**: Optimized queries for time-series data
- **Redis Caching**: Fast lookups and auto-unblock scheduling
- **Async Processing**: Non-blocking event processing
- **Connection Pooling**: Efficient database connections

### Deployment Options
- **Docker Compose**: Single-machine deployment
- **Kubernetes**: Container orchestration for scale
- **Load Balancing**: Multiple backend instances
- **Database Clustering**: PostgreSQL replication

## Monitoring and Observability

### Health Checks
- Backend API health endpoint
- Database connectivity monitoring
- Redis availability checks
- Agent heartbeat mechanism

### Logging Strategy
- Structured logging with JSON format
- Log levels: DEBUG, INFO, WARNING, ERROR, CRITICAL
- Centralized log aggregation ready
- Security event audit trail

## Future Enhancements

### Planned Features
- Machine learning threat detection
- Threat intelligence integration
- Advanced analytics and reporting
- Multi-tenant support
- SIEM integration capabilities
- Mobile dashboard application