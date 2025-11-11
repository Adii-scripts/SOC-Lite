#!/bin/bash

# SoC Lite Production Setup Script

set -e

echo "🚀 SoC Lite Production Setup"
echo "============================"

# Check if running as root
if [[ $EUID -ne 0 ]]; then
   echo "❌ This script must be run as root for production setup"
   exit 1
fi

# Check system requirements
echo "🔍 Checking system requirements..."

# Check OS
if [[ ! -f /etc/os-release ]]; then
    echo "❌ Cannot determine OS version"
    exit 1
fi

source /etc/os-release
echo "✅ OS: $PRETTY_NAME"

# Check available memory
MEMORY_GB=$(free -g | awk '/^Mem:/{print $2}')
if [[ $MEMORY_GB -lt 4 ]]; then
    echo "⚠️  Warning: Less than 4GB RAM available. Production deployment may be limited."
fi

# Check disk space
DISK_SPACE=$(df -BG / | awk 'NR==2{print $4}' | sed 's/G//')
if [[ $DISK_SPACE -lt 20 ]]; then
    echo "❌ Insufficient disk space. Need at least 20GB free."
    exit 1
fi

echo "✅ System requirements check passed"

# Install system dependencies
echo "📦 Installing system dependencies..."

if command -v apt-get &> /dev/null; then
    # Ubuntu/Debian
    apt-get update
    apt-get install -y \
        docker.io \
        docker-compose \
        iptables \
        tcpdump \
        nmap \
        net-tools \
        curl \
        wget \
        unzip \
        python3 \
        python3-pip \
        libpcap-dev \
        build-essential
elif command -v yum &> /dev/null; then
    # CentOS/RHEL
    yum update -y
    yum install -y \
        docker \
        docker-compose \
        iptables \
        tcpdump \
        nmap \
        net-tools \
        curl \
        wget \
        unzip \
        python3 \
        python3-pip \
        libpcap-devel \
        gcc
else
    echo "❌ Unsupported package manager. Please install dependencies manually."
    exit 1
fi

# Start and enable Docker
systemctl start docker
systemctl enable docker

# Add current user to docker group (if not root)
if [[ $SUDO_USER ]]; then
    usermod -aG docker $SUDO_USER
    echo "✅ Added $SUDO_USER to docker group"
fi

echo "✅ System dependencies installed"

# Setup network monitoring capabilities
echo "🌐 Setting up network monitoring..."

# Enable packet capture for non-root users
setcap cap_net_raw,cap_net_admin+eip /usr/bin/tcpdump

# Create network monitoring group
groupadd -f netmon
echo "✅ Network monitoring group created"

# Setup firewall integration
echo "🛡️ Setting up firewall integration..."

# Backup existing iptables rules
iptables-save > /etc/iptables.backup.$(date +%Y%m%d_%H%M%S)

# Create iptables chain for SoC
iptables -t filter -N SOC_BLOCK 2>/dev/null || true
iptables -t filter -I INPUT -j SOC_BLOCK 2>/dev/null || true

echo "✅ Firewall integration setup complete"

# Create production directories
echo "📁 Creating production directories..."

mkdir -p /opt/soc-lite-production/{logs,data,config,ssl}
mkdir -p /var/log/soc-lite
mkdir -p /etc/soc-lite

# Set permissions
chown -R $SUDO_USER:$SUDO_USER /opt/soc-lite-production 2>/dev/null || true
chmod 755 /opt/soc-lite-production
chmod 750 /var/log/soc-lite

echo "✅ Production directories created"

# Download GeoIP database
echo "🌍 Downloading GeoIP database..."

GEOIP_DIR="/opt/soc-lite-production/data"
GEOIP_URL="https://download.maxmind.com/app/geoip_download?edition_id=GeoLite2-City&license_key=YOUR_LICENSE_KEY&suffix=tar.gz"

# Note: Users need to get their own MaxMind license key
echo "⚠️  To enable GeoIP functionality:"
echo "   1. Sign up at https://www.maxmind.com/en/geolite2/signup"
echo "   2. Download GeoLite2-City.mmdb"
echo "   3. Place it in $GEOIP_DIR/GeoLite2-City.mmdb"

# Setup log rotation
echo "📋 Setting up log rotation..."

cat > /etc/logrotate.d/soc-lite << EOF
/var/log/soc-lite/*.log {
    daily
    rotate 30
    compress
    delaycompress
    missingok
    notifempty
    create 644 root root
    postrotate
        systemctl reload soc-lite-agent 2>/dev/null || true
    endscript
}
EOF

echo "✅ Log rotation configured"

# Create systemd service
echo "⚙️ Creating systemd service..."

cat > /etc/systemd/system/soc-lite-production.service << EOF
[Unit]
Description=SoC Lite Production Security Monitoring
After=docker.service
Requires=docker.service

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=/opt/soc-lite-production
ExecStart=/usr/bin/docker-compose -f docker-compose.prod.yml up -d
ExecStop=/usr/bin/docker-compose -f docker-compose.prod.yml down
TimeoutStartSec=0

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable soc-lite-production

echo "✅ Systemd service created"

# Setup SSL certificates (self-signed for demo)
echo "🔒 Setting up SSL certificates..."

SSL_DIR="/opt/soc-lite-production/ssl"
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
    -keyout $SSL_DIR/server.key \
    -out $SSL_DIR/server.crt \
    -subj "/C=US/ST=State/L=City/O=Organization/CN=soc-lite.local"

chmod 600 $SSL_DIR/server.key
chmod 644 $SSL_DIR/server.crt

echo "✅ SSL certificates generated"

# Create production environment file
echo "🔧 Creating production environment..."

cat > /opt/soc-lite-production/.env.production << EOF
# Database Configuration
POSTGRES_USER=soc_user
POSTGRES_PASSWORD=$(openssl rand -base64 32)
POSTGRES_DB=soc_lite_prod

# Redis Configuration
REDIS_PASSWORD=$(openssl rand -base64 32)

# Application Security
SECRET_KEY=$(openssl rand -base64 64)
JWT_SECRET=$(openssl rand -base64 64)

# Domain Configuration
DOMAIN_NAME=soc-lite.local

# Monitoring Configuration
GRAFANA_PASSWORD=$(openssl rand -base64 16)

# Threat Intelligence
THREAT_FEEDS=https://feodotracker.abuse.ch/downloads/ipblocklist.txt,https://www.spamhaus.org/drop/drop.txt

# Production Settings
ENVIRONMENT=production
LOG_LEVEL=INFO
EOF

chmod 600 /opt/soc-lite-production/.env.production

echo "✅ Production environment configured"

# Setup monitoring
echo "📊 Setting up monitoring..."

# Create Prometheus configuration
mkdir -p /opt/soc-lite-production/config/prometheus
cat > /opt/soc-lite-production/config/prometheus/prometheus.yml << EOF
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'soc-lite-backend'
    static_configs:
      - targets: ['backend:8000']
  
  - job_name: 'soc-lite-agent'
    static_configs:
      - targets: ['agent:8001']
  
  - job_name: 'node-exporter'
    static_configs:
      - targets: ['localhost:9100']
EOF

echo "✅ Monitoring configuration created"

# Final security hardening
echo "🔒 Applying security hardening..."

# Disable unnecessary services
systemctl disable cups 2>/dev/null || true
systemctl disable bluetooth 2>/dev/null || true

# Set kernel parameters for network monitoring
cat >> /etc/sysctl.conf << EOF

# SoC Lite Production Settings
net.core.rmem_max = 134217728
net.core.wmem_max = 134217728
net.ipv4.tcp_rmem = 4096 65536 134217728
net.ipv4.tcp_wmem = 4096 65536 134217728
net.core.netdev_max_backlog = 5000
EOF

sysctl -p

echo "✅ Security hardening applied"

# Create startup script
cat > /opt/soc-lite-production/start-production.sh << 'EOF'
#!/bin/bash

echo "🚀 Starting SoC Lite Production..."

# Load environment
source .env.production

# Start services
docker-compose -f docker-compose.prod.yml up -d

# Wait for services to be ready
echo "⏳ Waiting for services to start..."
sleep 30

# Check health
./scripts/production-health-check.sh

echo "✅ SoC Lite Production started successfully!"
echo "🌐 Dashboard: https://localhost"
echo "📊 Grafana: http://localhost:3001"
echo "🔍 Kibana: http://localhost:5601"
EOF

chmod +x /opt/soc-lite-production/start-production.sh

echo ""
echo "🎉 SoC Lite Production Setup Complete!"
echo "======================================"
echo ""
echo "📋 Next Steps:"
echo "1. Copy your project files to /opt/soc-lite-production/"
echo "2. Edit /opt/soc-lite-production/.env.production with your settings"
echo "3. Run: cd /opt/soc-lite-production && ./start-production.sh"
echo ""
echo "🌐 Access Points:"
echo "• Dashboard: https://localhost"
echo "• Grafana: http://localhost:3001"
echo "• Kibana: http://localhost:5601"
echo "• Prometheus: http://localhost:9090"
echo ""
echo "📚 Documentation: /opt/soc-lite-production/README.md"
echo ""
echo "⚠️  Important:"
echo "• Change default passwords in .env.production"
echo "• Configure your domain name and SSL certificates"
echo "• Set up proper firewall rules for your environment"
echo "• Download GeoIP database for location tracking"
echo ""