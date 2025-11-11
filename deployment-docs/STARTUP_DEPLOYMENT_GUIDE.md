# 🚀 SOC Lite Production Deployment for Startups

## 🎯 Overview: Real-World Startup Implementation

This guide shows you how to deploy SOC Lite across multiple devices in your startup and create a centralized security monitoring system.

### 🏗️ Architecture for Startup Environment

```
                    ┌─────────────────────────────────────┐
                    │         CENTRAL SOC SERVER         │
                    │    (Your Main Security Hub)        │
                    │                                     │
                    │  ┌─────────────┐ ┌─────────────┐   │
                    │  │  Dashboard  │ │   Backend   │   │
                    │  │   (React)   │ │  (FastAPI)  │   │
                    │  └─────────────┘ └─────────────┘   │
                    │  ┌─────────────┐ ┌─────────────┐   │
                    │  │ PostgreSQL  │ │    Redis    │   │
                    │  │ (Database)  │ │   (Cache)   │   │
                    │  └─────────────┘ └─────────────┘   │
                    └─────────────────┬───────────────────┘
                                      │
                    ┌─────────────────┼───────────────────┐
                    │                 │                   │
            ┌───────▼──────┐  ┌──────▼──────┐  ┌────────▼────────┐
            │   Employee   │  │   Server    │  │    Network      │
            │   Laptops    │  │  Machines   │  │   Equipment     │
            │              │  │             │  │                 │
            │ ┌──────────┐ │  │ ┌─────────┐ │  │ ┌─────────────┐ │
            │ │SOC Agent │ │  │ │SOC Agent│ │  │ │ Log Forwarder│ │
            │ └──────────┘ │  │ └─────────┘ │  │ └─────────────┘ │
            └──────────────┘  └─────────────┘  └─────────────────┘
```

## 📋 Step-by-Step Deployment Process

### Phase 1: Central SOC Server Setup (30 minutes)

#### 1.1 Choose Your Central Server
**Options for Startups:**
- **Cloud VM** (AWS EC2, Google Cloud, DigitalOcean) - $20-50/month
- **Physical Server** in office - One-time cost
- **Dedicated Laptop/Desktop** - Repurpose existing hardware

**Minimum Requirements:**
- 4 CPU cores
- 8GB RAM  
- 100GB storage
- Ubuntu 20.04+ or similar Linux
- Static IP or domain name

#### 1.2 Install Docker and Dependencies
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Reboot to apply changes
sudo reboot
```###
# 1.3 Deploy SOC Lite Central Server
```bash
# Clone the repository
git clone <your-soc-lite-repo>
cd soc-lite-production

# Create production environment file
cp .env.example .env.production

# Edit configuration for your startup
nano .env.production
```

**Production Environment Configuration:**
```bash
# Database Configuration
DATABASE_URL=postgresql+asyncpg://soc_user:CHANGE_THIS_PASSWORD@postgres:5432/soc_lite
POSTGRES_PASSWORD=CHANGE_THIS_PASSWORD

# Redis Configuration  
REDIS_URL=redis://redis:6379

# Security Settings
SECRET_KEY=your-super-secret-key-here
JWT_SECRET=another-secret-key-for-jwt

# Network Configuration
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8000
FRONTEND_HOST=0.0.0.0
FRONTEND_PORT=3000

# Your startup's domain/IP
SOC_SERVER_URL=https://soc.yourstartup.com
# or use IP: SOC_SERVER_URL=http://192.168.1.100:8000

# Email notifications (optional)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=alerts@yourstartup.com
SMTP_PASSWORD=your-email-password

# Slack notifications (optional)
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/YOUR/SLACK/WEBHOOK
```

#### 1.4 Start the Central SOC System
```bash
# Start in production mode
docker-compose -f docker-compose.prod.yml up -d

# Verify all services are running
docker-compose ps

# Check logs
docker-compose logs -f
```

### Phase 2: Network Configuration (15 minutes)

#### 2.1 Configure Firewall Rules
```bash
# Allow SOC traffic
sudo ufw allow 8000/tcp  # Backend API
sudo ufw allow 3000/tcp  # Dashboard
sudo ufw allow 22/tcp    # SSH access
sudo ufw enable
```

#### 2.2 Set Up Domain/DNS (Optional but Recommended)
```bash
# If using a domain, point these subdomains to your server:
# soc.yourstartup.com -> Your server IP
# api.yourstartup.com -> Your server IP (for API)
```

#### 2.3 SSL Certificate Setup (Production Security)
```bash
# Install Certbot for free SSL
sudo apt install certbot nginx -y

# Configure Nginx reverse proxy
sudo nano /etc/nginx/sites-available/soc-lite
```

**Nginx Configuration:**
```nginx
server {
    listen 80;
    server_name soc.yourstartup.com;
    
    location / {
        proxy_pass http://localhost:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
    
    location /api/ {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
    
    location /ws {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

```bash
# Enable site and get SSL certificate
sudo ln -s /etc/nginx/sites-available/soc-lite /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
sudo certbot --nginx -d soc.yourstartup.com
```#
## Phase 3: Deploy Agents to All Devices (20 minutes per device type)

Now we'll install lightweight monitoring agents on all your startup's devices to send security data to the central SOC server.

#### 3.1 Create Lightweight Agent for Employee Laptops#
### 3.2 Create Agent Installation Scripts

**For Linux/macOS (employees' laptops):**#### 3
.3 Deploy Agents to All Startup Devices

**Step 1: Prepare Installation Files**
```bash
# On your SOC server, make installation scripts available
cd soc-lite-production
python3 -m http.server 8080 &

# Or upload to your website/GitHub for easy access
```

**Step 2: Install on Employee Laptops**

**For Linux/macOS employees:**
```bash
# Send this command to employees via Slack/email
curl -sSL http://your-soc-server.com:8080/agents/install-agent-linux.sh | sudo bash
```

**For Windows employees:**
```powershell
# Run as Administrator in PowerShell
Set-ExecutionPolicy Bypass -Scope Process
iex ((New-Object System.Net.WebClient).DownloadString('http://your-soc-server.com:8080/agents/install-agent-windows.ps1'))
```

**Step 3: Install on Servers**
```bash
# For your startup's servers (web servers, databases, etc.)
curl -sSL http://your-soc-server.com:8080/agents/install-agent-linux.sh | sudo bash
```

### Phase 4: Centralized Monitoring Dashboard (10 minutes)

#### 4.1 Create Multi-Device Dashboard

Now you'll have a centralized view of ALL devices in your startup:#### 
4.2 Access Your Centralized Dashboard

**Web Dashboard (Recommended):**
```bash
# Open in browser
https://soc.yourstartup.com
# or
http://your-server-ip:3000
```

**Command Line Dashboard:**
```bash
# One-time view
python3 create-centralized-dashboard.py --once

# Continuous monitoring (refreshes every 30 seconds)
python3 create-centralized-dashboard.py

# Custom refresh rate
python3 create-centralized-dashboard.py --refresh 10
```

**Example Dashboard Output:**
```
================================================================================
🛡️  STARTUP SECURITY OPERATIONS CENTER DASHBOARD
================================================================================
📅 2025-11-03 18:30:15

📊 SYSTEM OVERVIEW
----------------------------------------
🖥️  Connected Devices: 12
📈 Total Events: 1,247
🚨 Active Alerts: 3
🚫 Blocked IPs: 2

🖥️  DEVICE STATUS
----------------------------------------
✅ Online: 11
❌ Offline: 1

Device Details:
Name                 | IP Address      | Platform    | Status   | Last Seen
---------------------------------------------------------------------------
alice-macbook        | 192.168.1.101   | Darwin      | 🟢 Online  | 2m ago
bob-laptop           | 192.168.1.102   | Linux       | 🟢 Online  | 1m ago
web-server-01        | 192.168.1.201   | Linux       | 🟢 Online  | Just now
database-server      | 192.168.1.202   | Linux       | 🟢 Online  | 3m ago
charlie-windows      | 192.168.1.103   | Windows     | 🔴 Offline | 2h ago

🚨 RECENT SECURITY THREATS
----------------------------------------
1. 🟠 2025-11-03 18:25:12 | failed_login from 203.0.113.10 (web-server-01)
2. 🟡 2025-11-03 18:20:45 | suspicious_process from 192.168.1.102 (bob-laptop)
3. 🟢 2025-11-03 18:15:30 | high_cpu_usage from 192.168.1.201 (web-server-01)

📈 RISK DISTRIBUTION (Last 24h)
----------------------------------------
🟢 Low      | ████████████████░░░░ | 156 ( 78.0%)
🟡 Medium   | ███░░░░░░░░░░░░░░░░░ |  28 ( 14.0%)
🟠 High     | ██░░░░░░░░░░░░░░░░░░ |  12 (  6.0%)
🔴 Critical | █░░░░░░░░░░░░░░░░░░░ |   4 (  2.0%)

🌐 NETWORK HEALTH
----------------------------------------
Overall Health: 🟢 Excellent (91.7%)
Agent Connectivity: 11/12 devices online
```

### Phase 5: Advanced Monitoring Features (15 minutes)

#### 5.1 Set Up Automated Alerts**
Configure Alerts:**
```bash
# Create alert configuration
python3 setup-startup-alerts.py --create-config

# Edit the configuration file
nano alert-config.json

# Test alerts
python3 setup-startup-alerts.py --test

# Start continuous alert monitoring
python3 setup-startup-alerts.py &
```

**Sample Alert Configuration:**
```json
{
  "email": {
    "enabled": true,
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "username": "alerts@yourstartup.com",
    "password": "your-app-password",
    "recipients": ["security@yourstartup.com", "cto@yourstartup.com"]
  },
  "slack": {
    "enabled": true,
    "webhook_url": "https://hooks.slack.com/services/YOUR/SLACK/WEBHOOK",
    "channel": "#security-alerts"
  },
  "alert_rules": {
    "critical_events": ["failed_login", "suspicious_process", "port_scan"],
    "device_offline_threshold": 300,
    "failed_login_threshold": 5
  }
}
```

## 🎯 Startup-Specific Benefits

### 1. **Cost-Effective Security**
- **Total Cost**: $20-50/month for cloud server
- **Replaces**: Expensive enterprise SOC solutions ($10,000+/month)
- **Scales**: From 5 to 500+ employees

### 2. **Real-Time Visibility**
- **See all devices** in your startup from one dashboard
- **Instant alerts** when employees' laptops are compromised
- **Track security events** across your entire infrastructure

### 3. **Compliance Ready**
- **Audit logs** for security compliance
- **Incident response** documentation
- **Risk assessment** reports for investors/customers

### 4. **Easy Employee Onboarding**
```bash
# New employee joins? Just run:
curl -sSL https://soc.yourstartup.com/install | sudo bash
# Their device is now monitored automatically
```

## 🚀 Production Checklist

### ✅ Pre-Deployment
- [ ] Central SOC server configured and running
- [ ] SSL certificates installed
- [ ] Firewall rules configured
- [ ] Domain name pointed to server
- [ ] Backup strategy implemented

### ✅ Agent Deployment
- [ ] Linux/macOS installation script tested
- [ ] Windows installation script tested
- [ ] All employee devices have agents installed
- [ ] All servers have agents installed
- [ ] Network equipment configured for log forwarding

### ✅ Monitoring Setup
- [ ] Centralized dashboard accessible
- [ ] Email alerts configured
- [ ] Slack notifications working
- [ ] SMS alerts for critical events (optional)
- [ ] Log rotation configured

### ✅ Team Training
- [ ] Security team trained on dashboard
- [ ] Incident response procedures documented
- [ ] Employee security awareness completed
- [ ] Regular security reviews scheduled

## 🔧 Maintenance & Operations

### Daily Tasks
```bash
# Check system health
python3 create-centralized-dashboard.py --once

# Review security alerts
curl http://localhost:8000/api/events/?severity=high

# Check agent connectivity
curl http://localhost:8000/api/events/?event_type=agent_heartbeat
```

### Weekly Tasks
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Restart services
docker-compose restart

# Review blocked IPs
curl http://localhost:8000/api/blocks/

# Check disk space
df -h
```

### Monthly Tasks
- Review and update security policies
- Analyze security trends and patterns
- Update agent software on all devices
- Test incident response procedures
- Review and rotate access credentials

## 📞 Support & Troubleshooting

### Common Issues

**Problem**: Agent not connecting to server
**Solution**: 
```bash
# Check network connectivity
curl http://your-soc-server.com:8000/health

# Check agent logs
tail -f /var/log/soc-agent.log

# Restart agent service
sudo systemctl restart soc-agent
```

**Problem**: Dashboard shows no data
**Solution**:
```bash
# Check backend logs
docker-compose logs backend

# Verify database connection
docker-compose exec postgres psql -U soc_user -d soc_lite -c "SELECT COUNT(*) FROM events;"

# Restart all services
docker-compose restart
```

**Problem**: Alerts not working
**Solution**:
```bash
# Test alert configuration
python3 setup-startup-alerts.py --test

# Check alert service logs
tail -f alert-manager.log

# Verify SMTP/Slack credentials
```

## 🎉 Success Metrics

After deployment, you should see:

- **100% device visibility**: All startup devices reporting to central SOC
- **<5 minute detection**: Security threats detected within 5 minutes
- **Automated response**: Malicious IPs blocked automatically
- **Real-time alerts**: Security team notified immediately of threats
- **Compliance ready**: Full audit trail of all security events

Your startup now has enterprise-grade security monitoring at a fraction of the cost! 🛡️