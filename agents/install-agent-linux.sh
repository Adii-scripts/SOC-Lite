#!/bin/bash
# SOC Lite Agent Installation Script for Linux/macOS
# Usage: curl -sSL https://your-server.com/install-agent.sh | sudo bash

set -e

# Configuration
SOC_SERVER_URL="${SOC_SERVER_URL:-http://192.168.1.100:8000}"
AGENT_DIR="/opt/soc-agent"
SERVICE_NAME="soc-agent"

echo "🛡️  Installing SOC Lite Security Agent..."
echo "📡 SOC Server: $SOC_SERVER_URL"

# Check if running as root
if [[ $EUID -ne 0 ]]; then
   echo "❌ This script must be run as root (use sudo)" 
   exit 1
fi

# Detect OS
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    OS="linux"
elif [[ "$OSTYPE" == "darwin"* ]]; then
    OS="macos"
else
    echo "❌ Unsupported operating system: $OSTYPE"
    exit 1
fi

echo "✅ Detected OS: $OS"

# Install Python and dependencies
echo "📦 Installing dependencies..."
if [[ "$OS" == "linux" ]]; then
    # Update package list
    apt-get update -qq
    
    # Install Python and pip
    apt-get install -y python3 python3-pip python3-venv curl
    
    # Install system monitoring tools
    apt-get install -y htop iotop net-tools
    
elif [[ "$OS" == "macos" ]]; then
    # Check if Homebrew is installed
    if ! command -v brew &> /dev/null; then
        echo "📦 Installing Homebrew..."
        /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
    fi
    
    # Install Python
    brew install python3
fi

# Create agent directory
echo "📁 Creating agent directory..."
mkdir -p "$AGENT_DIR"
cd "$AGENT_DIR"

# Download agent script
echo "⬇️  Downloading agent..."
curl -sSL "https://raw.githubusercontent.com/your-repo/soc-lite-production/main/agents/lightweight-agent.py" -o agent.py
chmod +x agent.py

# Create Python virtual environment
echo "🐍 Setting up Python environment..."
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
pip install --upgrade pip
pip install aiohttp psutil

# Create configuration file
echo "⚙️  Creating configuration..."
cat > config.env << EOF
SOC_SERVER_URL=$SOC_SERVER_URL
AGENT_ID=$(hostname)
LOG_LEVEL=INFO
EOF

# Create systemd service (Linux) or launchd service (macOS)
echo "🔧 Creating system service..."

if [[ "$OS" == "linux" ]]; then
    # Create systemd service
    cat > /etc/systemd/system/$SERVICE_NAME.service << EOF
[Unit]
Description=SOC Lite Security Agent
After=network.target
Wants=network.target

[Service]
Type=simple
User=root
WorkingDirectory=$AGENT_DIR
EnvironmentFile=$AGENT_DIR/config.env
ExecStart=$AGENT_DIR/venv/bin/python $AGENT_DIR/agent.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF

    # Enable and start service
    systemctl daemon-reload
    systemctl enable $SERVICE_NAME
    systemctl start $SERVICE_NAME
    
    echo "✅ Service status:"
    systemctl status $SERVICE_NAME --no-pager -l
    
elif [[ "$OS" == "macos" ]]; then
    # Create launchd plist
    cat > /Library/LaunchDaemons/com.soclite.agent.plist << EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.soclite.agent</string>
    <key>ProgramArguments</key>
    <array>
        <string>$AGENT_DIR/venv/bin/python</string>
        <string>$AGENT_DIR/agent.py</string>
    </array>
    <key>WorkingDirectory</key>
    <string>$AGENT_DIR</string>
    <key>EnvironmentVariables</key>
    <dict>
        <key>SOC_SERVER_URL</key>
        <string>$SOC_SERVER_URL</string>
    </dict>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
    <key>StandardOutPath</key>
    <string>/var/log/soc-agent.log</string>
    <key>StandardErrorPath</key>
    <string>/var/log/soc-agent.log</string>
</dict>
</plist>
EOF

    # Load and start service
    launchctl load /Library/LaunchDaemons/com.soclite.agent.plist
    launchctl start com.soclite.agent
    
    echo "✅ Service loaded and started"
fi

# Create log rotation
echo "📝 Setting up log rotation..."
if [[ "$OS" == "linux" ]]; then
    cat > /etc/logrotate.d/soc-agent << EOF
/var/log/soc-agent.log {
    daily
    rotate 7
    compress
    delaycompress
    missingok
    notifempty
    create 644 root root
    postrotate
        systemctl reload $SERVICE_NAME
    endscript
}
EOF
fi

# Test connection to SOC server
echo "🔍 Testing connection to SOC server..."
if curl -sSf "$SOC_SERVER_URL/health" > /dev/null 2>&1; then
    echo "✅ Successfully connected to SOC server"
else
    echo "⚠️  Warning: Could not connect to SOC server at $SOC_SERVER_URL"
    echo "   Please check the server URL and network connectivity"
fi

echo ""
echo "🎉 SOC Lite Agent installation completed!"
echo ""
echo "📊 Monitor agent status:"
if [[ "$OS" == "linux" ]]; then
    echo "   sudo systemctl status $SERVICE_NAME"
    echo "   sudo journalctl -u $SERVICE_NAME -f"
elif [[ "$OS" == "macos" ]]; then
    echo "   sudo launchctl list | grep soclite"
    echo "   tail -f /var/log/soc-agent.log"
fi
echo ""
echo "🔧 Configuration file: $AGENT_DIR/config.env"
echo "📝 Log file: /var/log/soc-agent.log"
echo ""
echo "🛡️  Your device is now protected by SOC Lite!"