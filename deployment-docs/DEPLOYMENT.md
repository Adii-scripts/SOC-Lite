# 🚀 SoC Lite Deployment Guide

## Quick Deployment

### 1. Prerequisites Check
```bash
# Verify Docker is installed
docker --version
docker-compose --version

# Verify ports are available
netstat -an | grep -E ':(3000|8000|5432|6379)'
```

### 2. One-Command Deployment
```bash
# Clone and start
git clone <repository-url>
cd soc-lite
./scripts/start.sh
```

### 3. Verify Deployment
```bash
# Check all services
docker-compose ps

# Test endpoints
curl http://localhost:8000/health
curl http://localhost:3000

# View logs
docker-compose logs -f
```

## Service URLs

| Service | URL | Description |
|---------|-----|-------------|
| Dashboard | http://localhost:3000 | Main SoC Lite interface |
| Backend API | http://localhost:8000 | REST API endpoints |
| API Docs | http://localhost:8000/docs | Interactive API documentation |
| WebSocket | ws://localhost:8000/ws | Real-time communication |

## Demo Scenarios

### Quick Demo
```bash
# Run interactive demo
./scripts/demo.sh

# Or specific scenarios
cd demo
python3 simulate_events.py --scenario brute_force
python3 simulate_events.py --scenario port_scan
python3 simulate_events.py --continuous
```

### Expected Demo Results

1. **Brute Force Attack**
   - Multiple failed login events
   - Risk score escalation
   - Automatic IP blocking
   - Real-time dashboard updates

2. **Port Scan Detection**
   - Network connection events
   - Port scan alert generation
   - High-risk classification

3. **Suspicious Process**
   - Process execution events
   - Command line analysis
   - Security alert generation

## Troubleshooting

### Common Issues

**Port Conflicts**
```bash
# Check what's using ports
lsof -i :3000
lsof -i :8000
lsof -i :5432
lsof -i :6379

# Stop conflicting services
sudo systemctl stop postgresql
sudo systemctl stop redis
```

**Docker Issues**
```bash
# Clean up Docker
docker-compose down -v
docker system prune -f

# Rebuild images
docker-compose build --no-cache
```

**Permission Issues**
```bash
# Fix script permissions
chmod +x scripts/*.sh

# Fix Docker permissions (Linux)
sudo usermod -aG docker $USER
```

### Service Health Checks

**Backend Health**
```bash
curl -f http://localhost:8000/health || echo "Backend unhealthy"
```

**Database Connection**
```bash
docker-compose exec postgres psql -U soc_user -d soc_lite -c "SELECT 1;"
```

**Redis Connection**
```bash
docker-compose exec redis redis-cli ping
```

### Log Analysis

**View All Logs**
```bash
docker-compose logs -f
```

**Service-Specific Logs**
```bash
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f postgres
docker-compose logs -f redis
```

## Production Considerations

### Security Hardening
- [ ] Change default passwords
- [ ] Enable HTTPS/TLS
- [ ] Configure firewall rules
- [ ] Set up proper authentication
- [ ] Enable audit logging

### Performance Tuning
- [ ] Configure database connection pooling
- [ ] Set Redis memory limits
- [ ] Enable log rotation
- [ ] Configure resource limits

### Monitoring Setup
- [ ] Health check endpoints
- [ ] Log aggregation
- [ ] Metrics collection
- [ ] Alert notifications

## Scaling Options

### Horizontal Scaling
```yaml
# docker-compose.override.yml
version: '3.8'
services:
  backend:
    deploy:
      replicas: 3
  
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
```

### Database Scaling
- PostgreSQL read replicas
- Connection pooling (PgBouncer)
- Database partitioning

### Caching Strategy
- Redis clustering
- Application-level caching
- CDN for static assets

## Backup Strategy

### Database Backup
```bash
# Create backup
docker-compose exec postgres pg_dump -U soc_user soc_lite > backup.sql

# Restore backup
docker-compose exec -T postgres psql -U soc_user soc_lite < backup.sql
```

### Configuration Backup
```bash
# Backup configuration
tar -czf soc-lite-config.tar.gz .env docker-compose.yml
```

## Maintenance

### Regular Tasks
```bash
# Update images
docker-compose pull
docker-compose up -d

# Clean old data
docker-compose exec postgres psql -U soc_user -d soc_lite -c "DELETE FROM events WHERE timestamp < NOW() - INTERVAL '30 days';"

# System cleanup
docker system prune -f
```

### Health Monitoring
```bash
# Create monitoring script
cat > monitor.sh << 'EOF'
#!/bin/bash
while true; do
    if ! curl -f http://localhost:8000/health > /dev/null 2>&1; then
        echo "$(date): Backend unhealthy" >> monitor.log
        # Add notification logic here
    fi
    sleep 60
done
EOF
```

## Support

### Getting Help
- Check logs: `docker-compose logs -f`
- Validate setup: `./scripts/validate.sh`
- Health check: `curl http://localhost:8000/health`
- API documentation: http://localhost:8000/docs

### Reporting Issues
1. Run validation script
2. Collect logs from all services
3. Note system specifications
4. Describe expected vs actual behavior

---

**🛡️ SoC Lite - Production-Ready Security Monitoring**