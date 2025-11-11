# SoC Lite Setup Guide

## Quick Start with Docker

1. **Clone and start all services:**
```bash
git clone <repository>
cd soc-lite
docker-compose up -d
```

2. **Access the dashboard:**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Manual Setup

### Backend Setup

1. **Install dependencies:**
```bash
cd backend
pip install -r requirements.txt
```

2. **Setup database:**
```bash
# Start PostgreSQL and Redis
docker run -d --name postgres -e POSTGRES_DB=soc_lite -e POSTGRES_USER=soc_user -e POSTGRES_PASSWORD=soc_password -p 5432:5432 postgres:15
docker run -d --name redis -p 6379:6379 redis:7-alpine
```

3. **Run backend:**
```bash
export DATABASE_URL="postgresql://soc_user:soc_password@localhost:5432/soc_lite"
export REDIS_URL="redis://localhost:6379"
uvicorn main:app --reload
```

### Frontend Setup

1. **Install dependencies:**
```bash
cd frontend
npm install
```

2. **Start development server:**
```bash
npm run dev
```

### Agent Setup

1. **Install dependencies:**
```bash
cd agent
pip install -r requirements.txt
```

2. **Run agent:**
```bash
python main.py
```

## Environment Variables

### Backend
- `DATABASE_URL`: PostgreSQL connection string
- `REDIS_URL`: Redis connection string

### Frontend
- `VITE_API_URL`: Backend API URL (default: http://localhost:8000)
- `VITE_WS_URL`: WebSocket URL (default: ws://localhost:8000)

### Agent
- `SOC_BACKEND_URL`: Backend URL (default: http://localhost:8000)
- `SOC_WEBSOCKET_URL`: WebSocket URL (default: ws://localhost:8000/ws)
- `SOC_DEBUG`: Enable debug logging (default: false)

## Demo Scenarios

Run the event simulator to test the system:

```bash
cd demo
python simulate_events.py --scenario brute_force
```

Available scenarios:
- `failed_login`: Single failed login
- `brute_force`: Multiple failed attempts
- `suspicious_process`: Malicious process execution
- `port_scan`: Network port scanning
- `mixed`: Random mix of events
- `continuous`: Continuous event generation

## Troubleshooting

### Backend Issues
- Check database connection
- Verify Redis is running
- Check logs: `docker-compose logs backend`

### Frontend Issues
- Clear browser cache
- Check console for errors
- Verify backend is accessible

### Agent Issues
- Check permissions for log file access
- Verify network connectivity to backend
- Run with debug mode: `SOC_DEBUG=true python main.py`

## Production Deployment

1. **Security considerations:**
- Change default passwords
- Use HTTPS/WSS in production
- Configure proper firewall rules
- Set up log rotation

2. **Performance tuning:**
- Adjust database connection pools
- Configure Redis memory limits
- Set appropriate log levels

3. **Monitoring:**
- Monitor system resources
- Set up health checks
- Configure alerting for system failures