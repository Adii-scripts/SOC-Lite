# 📊 Monitoring Tools

Real-time monitoring and network analysis tools for observing SOC Lite system behavior and security events.

## 📋 Available Tools

### 🔍 `monitor_attacks.py`
**Live security event monitoring dashboard**

**Features:**
- Real-time event streaming
- Risk score tracking
- Alert monitoring
- IP block notifications
- System status overview

**Usage:**
```bash
python3 monitor_attacks.py
```

**Monitoring Modes:**
1. **Live Monitor** - Real-time event stream with color-coded severity
2. **Current Status** - Snapshot of system state and recent activity

**Display Format:**
```
Time     | Severity | Source IP       | Event Type           | Risk Score
----------------------------------------------------------------------
16:53:35 | 🟡 MEDIUM   | 192.168.1.100   | failed_login         | Risk:  45
16:53:37 | 🟠 HIGH     | 192.168.1.100   | failed_login         | Risk:  70
16:53:40 | 🔴 CRITICAL | 192.168.1.100   | failed_login         | Risk: 110
```

---

### 🌐 `network_monitor.py`
**Real network traffic monitoring and attack detection**

**Features:**
- Live network connection monitoring
- Port scan detection
- Connection flood detection
- nmap process monitoring
- Real attack detection (not simulation)

**Usage:**
```bash
python3 network_monitor.py
```

**Detection Capabilities:**
- **Port Scanning** - Detects rapid port connections
- **Connection Flooding** - Identifies DDoS attempts
- **nmap Detection** - Monitors for scanning tools
- **Network Reconnaissance** - Tracks suspicious patterns

**Monitoring Methods:**
- `netstat` analysis for connection tracking
- `lsof` monitoring for service connections
- Process monitoring for attack tools
- Pattern analysis for threat detection

## 🎯 How to Use

### Live Event Monitoring:
1. **Start Monitoring:**
   ```bash
   python3 monitor_attacks.py
   ```

2. **Choose Mode:**
   - Option 1: Live real-time monitoring
   - Option 2: Current status snapshot

3. **Run Attacks:**
   ```bash
   # In another terminal
   python3 ../attack-simulation/realtime_bruteforce_demo.py
   ```

4. **Watch Detection:**
   - Events appear in real-time
   - Color-coded severity levels
   - Automatic escalation alerts

### Network Traffic Monitoring:
1. **Start Network Monitor:**
   ```bash
   python3 network_monitor.py
   ```

2. **Run Real Attacks:**
   ```bash
   # In another terminal
   nmap -sS localhost
   # or
   python3 ../attack-simulation/attack_demo.py
   ```

3. **Observe Detection:**
   - Real network activity detected
   - Attack patterns identified
   - Events sent to SOC system

## 📈 Monitoring Features

### Event Categories:
- **🔐 Authentication Events** - Login attempts, failures
- **🌐 Network Events** - Port scans, connections
- **⚙️ Process Events** - Suspicious commands, malware
- **🚨 Security Alerts** - High-risk activities

### Severity Levels:
- **🟢 Low (0-30)** - Normal activity, logged only
- **🟡 Medium (31-60)** - Suspicious activity, alert generated
- **🟠 High (61-99)** - Malicious activity, auto-blocked
- **🔴 Critical (100+)** - Severe threats, permanent block

### Real-time Notifications:
- **Event Detection** - Immediate event logging
- **Risk Escalation** - Progressive threat assessment
- **Auto-blocking** - Automatic IP blocking notifications
- **System Status** - Health and performance metrics

## 🔧 Configuration

### Network Monitor Settings:
- **Port Scan Threshold**: 10 ports in 30 seconds
- **Connection Flood**: 20+ simultaneous connections
- **Monitoring Interval**: 1-2 seconds
- **Detection Window**: 30 seconds for pattern analysis

### Event Monitor Settings:
- **Refresh Rate**: 2 seconds for live monitoring
- **Event Limit**: 10 most recent events
- **Alert Tracking**: 5 most recent alerts
- **Block Monitoring**: All active IP blocks

## 📊 Integration

These monitoring tools integrate with:
- **SOC Backend API** - Real-time event ingestion
- **WebSocket Streams** - Live event notifications
- **Dashboard UI** - Visual monitoring interface
- **IP Blocking System** - Block status and enforcement