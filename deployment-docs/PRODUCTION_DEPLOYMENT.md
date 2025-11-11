# 🚀 SoC Lite Production Deployment Guide

This guide will help you deploy SoC Lite in a production environment with real threat detection capabilities.

## 📋 Prerequisites

### System Requirements
- **OS**: Ubuntu 20.04+ / CentOS 8+ / RHEL 8+
- **CPU**: 4+ cores (8+ recommended)
- **RAM**: 8GB minimum (16GB+ recommended)
- **Storage**: 100GB+ SSD
- **Network**: Dedicated interface for monitoring

### Required Privileges
- Root access for initial setup
- Network packet capture capabilities
- Firewall management permissions

## 🛠️ Installation Steps

### 1. System Preparation
```bash
# Run as root
sudo ./scripts/production-setup.sh
```

This script will:
- Install system dependencies
- Configure Docker and networking
- Set up firewall integration
- Create production directories
- Generate SSL certificates
- Configure system services

### 2. Configuration
```bash
# Copy and customize environment
cp .env.production.example .env.production
nano .env.production
```

**Critical settings to change:**
- All passwords and secrets
- Domain name and SSL paths
- Network interfaces to monitor
- Threat intelligence feeds
- Integration endpoints

### 3. Deploy Services
```bash
# Start production deployment
docker-compose -f docker-compose.prod.yml up -d

# Verify deployment
./scripts/production-health-check.sh
```

### 4. Initial Configuration
```bash
# Create admin user
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"secure_password","role":"admin"}'

# Configure threat feeds
curl -X POST http://localhost:8000/api/threat-intel/feeds \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{"url":"https://feodotracker.abuse.ch/downloads/ipblocklist.txt"}'
```

## 🔧 Production Configuration

### Network Monitoring Setup
```yaml
# config/network-monitoring.yml
interfaces:
  - eth0        # Primary interface
  - eth1        # DMZ interface

monitoring:
  packet_capture: true
  deep_inspection: true
  geoip_enabled: true
  
thresholds:
  port_scan: 15
  ddos: 1000
  connection_rate: 500
```

### Log Integration
```yaml
# config/log-sources.yml
sources:
  - type: syslog
    path: /var/log/auth.log
    parser: standard_syslog
    
  - type: apache
    path: /var/log/apache2/access.log
    parser: apache_combined
    
  - type: nginx
    path: /var/log/nginx/access.log
    parser: nginx_combined
```

### Firewall Integration
```bash
# Configure iptables integration
sudo ./scripts/setup-firewall-integration.sh

# Test IP blocking
curl -X POST http://localhost:8000/api/blocks/ \
  -H "Content-Type: application/json" \
  -d '{"ip_address":"192.168.1.100","reason":"Test block"}'
```

## 🛡️ Security Hardening

### SSL/TLS Configuration
```bash
# Generate production certificates
openssl req -x509 -nodes -days 365 -newkey rsa:4096 \
  -keyout ssl/server.key \
  -out ssl/server.crt \
  -config ssl/openssl.conf

# Or use Let's Encrypt
certbot certonly --standalone -d soc-lite.yourdomain.com
```

### Authentication Setup
```bash
# Enable LDAP/AD integration
docker-compose exec backend python manage.py configure_ldap \
  --server ldap://dc.company.com \
  --base-dn "DC=company,DC=com"

# Configure SAML SSO
docker-compose exec backend python manage.py configure_saml \
  --idp-url https://sso.company.com/saml
```

### Network Security
```bash
# Configure network segmentation
iptables -A INPUT -s 10.0.0.0/8 -j ACCEPT
iptables -A INPUT -s 172.16.0.0/12 -j ACCEPT
iptables -A INPUT -s 192.168.0.0/16 -j ACCEPT
iptables -A INPUT -j DROP

# Enable fail2ban integration
systemctl enable fail2ban
systemctl start fail2ban
```

## 📊 Monitoring & Alerting

### Grafana Dashboards
Access: http://localhost:3001
- Default login: admin / (check .env.production)
- Import dashboards from `config/grafana/dashboards/`

### Prometheus Metrics
Access: http://localhost:9090
- Monitors system health
- Tracks detection performance
- Alerts on anomalies

### Elasticsearch & Kibana
Access: http://localhost:5601
- Log aggregation and analysis
- Custom dashboards for security events
- Advanced threat hunting queries

## 🔄 Integration Setup

### SIEM Integration
```bash
# Splunk Universal Forwarder
./scripts/setup-splunk-integration.sh

# ELK Stack
./scripts/setup-elk-integration.sh

# QRadar
./scripts/setup-qradar-integration.sh
```

### Notification Setup
```bash
# Slack integration
curl -X POST http://localhost:8000/api/integrations/slack \
  -H "Content-Type: application/json" \
  -d '{"webhook_url":"https://hooks.slack.com/services/..."}'

# Email alerts
curl -X POST http://localhost:8000/api/integrations/email \
  -H "Content-Type: application/json" \
  -d '{"smtp_server":"smtp.company.com","from_address":"soc@company.com"}'
```

### Ticketing Integration
```bash
# ServiceNow
curl -X POST http://localhost:8000/api/integrations/servicenow \
  -H "Content-Type: application/json" \
  -d '{"instance":"company.service-now.com","username":"soc_user"}'

# Jira
curl -X POST http://localhost:8000/api/integrations/jira \
  -H "Content-Type: application/json" \
  -d '{"url":"https://company.atlassian.net","username":"soc_user"}'
```

## 🎯 Real Attack Testing

### Network Attacks
```bash
# Test port scan detection
nmap -sS -p 1-1000 target_ip

# Test DDoS detection
hping3 -S -p 80 --flood target_ip

# Test vulnerability scanning
nikto -h target_ip
```

### System Attacks
```bash
# Test privilege escalation detection
sudo su -

# Test suspicious process detection
powershell -enc aGVsbG8gd29ybGQ=

# Test file integrity monitoring
echo "malicious" > /etc/passwd.backup
```

### Application Attacks
```bash
# Test SQL injection detection
curl "http://target/login?user=admin'OR'1'='1"

# Test XSS detection
curl "http://target/search?q=<script>alert('xss')</script>"

# Test file upload scanning
curl -F "file=@malware.exe" http://target/upload
```

## 📈 Performance Tuning

### Database Optimization
```sql
-- PostgreSQL tuning
ALTER SYSTEM SET shared_buffers = '2GB';
ALTER SYSTEM SET effective_cache_size = '6GB';
ALTER SYSTEM SET maintenance_work_mem = '512MB';
ALTER SYSTEM SET checkpoint_completion_target = 0.9;
SELECT pg_reload_conf();
```

### Redis Optimization
```bash
# Redis configuration
echo "maxmemory 2gb" >> /etc/redis/redis.conf
echo "maxmemory-policy allkeys-lru" >> /etc/redis/redis.conf
systemctl restart redis
```

### Agent Performance
```yaml
# config/agent-performance.yml
performance:
  max_events_per_second: 2000
  batch_size: 200
  worker_threads: 8
  memory_limit: 1024MB
  
packet_capture:
  buffer_size: 64MB
  timeout: 100ms
  promiscuous_mode: true
```

## 🔄 Backup & Recovery

### Automated Backups
```bash
# Setup automated backups
./scripts/setup-backups.sh

# Manual backup
./scripts/backup-production.sh

# Restore from backup
./scripts/restore-production.sh backup_20241101_120000.tar.gz
```

### Disaster Recovery
```bash
# Create disaster recovery plan
./scripts/create-dr-plan.sh

# Test disaster recovery
./scripts/test-dr-scenario.sh

# Failover to backup site
./scripts/failover-to-backup.sh
```

## 📋 Maintenance

### Regular Maintenance
```bash
# Weekly maintenance
./scripts/weekly-maintenance.sh

# Update threat intelligence
./scripts/update-threat-feeds.sh

# Clean old data
./scripts/cleanup-old-data.sh
```

### Security Updates
```bash
# Update system packages
./scripts/security-updates.sh

# Update Docker images
docker-compose -f docker-compose.prod.yml pull
docker-compose -f docker-compose.prod.yml up -d

# Update threat signatures
./scripts/update-signatures.sh
```

### Health Monitoring
```bash
# Continuous health monitoring
./scripts/production-health-check.sh

# Performance monitoring
./scripts/performance-check.sh

# Security audit
./scripts/security-audit.sh
```

## 🆘 Troubleshooting

### Common Issues

**High Memory Usage**
```bash
# Check memory usage
docker stats
free -h

# Optimize memory settings
echo "vm.swappiness=10" >> /etc/sysctl.conf
sysctl -p
```

**Network Monitoring Issues**
```bash
# Check interface permissions
ls -la /dev/net/tun
getcap /usr/bin/tcpdump

# Verify packet capture
tcpdump -i eth0 -c 10
```

**Database Connection Issues**
```bash
# Check PostgreSQL status
docker-compose exec postgres pg_isready

# Check connections
docker-compose exec postgres psql -U soc_user -c "SELECT * FROM pg_stat_activity;"
```

### Log Analysis
```bash
# Backend logs
docker-compose logs backend | tail -100

# Agent logs
docker-compose logs agent | grep ERROR

# System logs
journalctl -u soc-lite-production -f
```

### Performance Issues
```bash
# Check system resources
htop
iotop
nethogs

# Database performance
docker-compose exec postgres psql -U soc_user -c "SELECT * FROM pg_stat_statements ORDER BY total_time DESC LIMIT 10;"

# Redis performance
docker-compose exec redis redis-cli info stats
```

## 📞 Support & Escalation

### Support Channels
- **Documentation**: `/opt/soc-lite-production/docs/`
- **Health Dashboard**: http://localhost:3001
- **Log Analysis**: http://localhost:5601
- **Metrics**: http://localhost:9090

### Escalation Procedures
1. **Level 1**: Automated response and self-healing
2. **Level 2**: SOC analyst investigation
3. **Level 3**: Security engineer intervention
4. **Level 4**: Incident response team activation

### Emergency Contacts
```bash
# Configure emergency contacts
./scripts/configure-emergency-contacts.sh

# Test alert escalation
./scripts/test-alert-escalation.sh
```

---

## 🎉 Production Deployment Complete!

Your SoC Lite production system is now ready for real-world threat detection and response. The system will automatically:

- Monitor network traffic for suspicious activity
- Detect and block malicious IPs
- Generate alerts for security incidents
- Integrate with your existing security infrastructure
- Provide real-time dashboards and reporting

**Next Steps:**
1. Configure your specific network environment
2. Integrate with existing security tools
3. Train your SOC team on the new system
4. Establish monitoring and maintenance procedures

**Remember**: This is a production security system. Ensure proper change management, testing, and documentation for all modifications.