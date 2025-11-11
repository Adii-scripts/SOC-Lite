# 🎬 SoC Lite Demo Guide

## 🚀 **System Status: FULLY OPERATIONAL**

### **✅ Services Running:**
- **Backend API**: http://localhost:8000 ✅
- **Frontend Dashboard**: http://localhost:3000 ✅
- **PostgreSQL Database**: Healthy ✅
- **Redis Cache**: Healthy ✅

### **📊 Current Data:**
- **Total Events**: 70
- **Active Alerts**: 47
- **Blocked IPs**: 5
- **Risk Distribution**: Critical(20), High(22), Medium(5), Low(23)

## 🎯 **How to Demo the System**

### **1. Access the Dashboard**
```bash
# Open in your browser:
http://localhost:3000
```

**What you'll see:**
- 🛡️ **SoC Lite** branding with cyber aesthetics
- 📊 **Real-time statistics** cards
- 📈 **Interactive charts** and visualizations
- 🎨 **Professional dark theme** with neon accents

### **2. Navigate Through Features**
Click on the sidebar to explore:

- **📊 Dashboard** - Overview with stats and charts
- **⚡ Live Feed** - Real-time event streaming
- **⚠️ Alerts** - Security alerts management
- **🚫 Blocked IPs** - IP blocking interface

### **3. Generate Live Demo Data**
```bash
# Interactive brute force demo (RECOMMENDED)
python3 tools/attack-simulation/realtime_bruteforce_demo.py

# Comprehensive attack demo
python3 tools/attack-simulation/attack_demo.py

# Or use original demo scenarios:
cd demo && source venv/bin/activate

# Brute force attack (creates critical alerts)
python simulate_events.py --scenario brute_force

# Port scanning (network threats)
python simulate_events.py --scenario port_scan

# Suspicious processes (malware detection)
python simulate_events.py --scenario suspicious_process

# Mixed realistic events
python simulate_events.py --scenario mixed

# Continuous simulation (for live demo)
python simulate_events.py --continuous
```

### **4. Monitor Real-time Activity**
```bash
# Live security event monitoring
python3 tools/monitoring/monitor_attacks.py

# Real network traffic monitoring
python3 tools/monitoring/network_monitor.py
```

### **5. Watch Real-time Updates**
- Events appear instantly on the dashboard
- Risk scores escalate with repeated attacks
- IPs get auto-blocked for high-risk events
- Charts and graphs update dynamically

## 🎨 **Visual Features**

### **Dashboard Highlights:**
- **Statistics Cards**: Live counters with trend indicators
- **Risk Distribution**: Pie chart showing threat levels
- **Events Timeline**: Area chart of activity over time
- **Top Threats**: List of most dangerous IP addresses
- **Recent Activity**: Live feed of latest security events

### **Color Coding:**
- 🟢 **Low Risk**: Green (0-30 points)
- 🟡 **Medium Risk**: Yellow (31-60 points)
- 🟠 **High Risk**: Orange (61-99 points)
- 🔴 **Critical Risk**: Red (100+ points)

### **Animations:**
- ✨ Smooth slide-in animations for new events
- 💫 Glowing hover effects on interactive elements
- 🌊 Pulsing indicators for active threats
- 🎭 Professional transitions between pages

## 🔥 **Demo Scenarios**

### **Scenario 1: Brute Force Attack**
```bash
python simulate_events.py --scenario brute_force
```
**Expected Result:**
- Multiple failed login attempts
- Risk score escalation (20 → 45 → 70 → 100+)
- Automatic IP blocking
- Critical alerts generation

### **Scenario 2: Network Reconnaissance**
```bash
python simulate_events.py --scenario port_scan
```
**Expected Result:**
- Port scanning detection
- Network connection events
- High-risk classification
- Security alerts

### **Scenario 3: Malware Detection**
```bash
python simulate_events.py --scenario suspicious_process
```
**Expected Result:**
- Suspicious PowerShell execution
- Command line analysis
- Process-based threats
- Medium to high risk events

### **Scenario 4: Mixed Threats**
```bash
python simulate_events.py --scenario mixed
```
**Expected Result:**
- Variety of security events
- Different risk levels
- Realistic threat landscape
- Comprehensive dashboard data

## 🛠️ **Advanced Testing Tools**

### **IP Blocking Verification**
```bash
# Check IP blocking status
python3 tools/ip-blocking/check_ip_blocking.py

# Test real IP blocking enforcement
python3 tools/ip-blocking/test_real_ip_blocking.py

# View complete IP blocking system overview
python3 tools/ip-blocking/ip_blocking_summary.py
```

### **Attack Simulation Options**
```bash
# Interactive brute force with real-time feedback
python3 tools/attack-simulation/realtime_bruteforce_demo.py

# Multi-vector attack demonstration
python3 tools/attack-simulation/attack_demo.py
```

### **Monitoring and Analysis**
```bash
# Live security event dashboard
python3 tools/monitoring/monitor_attacks.py

# Real network attack detection
python3 tools/monitoring/network_monitor.py
```

## 🛠️ **Troubleshooting**

### **If Dashboard Shows No Data:**
1. Check API connection: http://localhost:8000/health
2. Verify services: `docker-compose ps`
3. Check logs: `docker-compose logs frontend`
4. Refresh browser and check console for errors

### **If Demo Events Don't Appear:**
1. Verify backend is receiving events: `curl http://localhost:8000/api/events/stats`
2. Check WebSocket connection in browser console
3. Try refreshing the dashboard page

### **Quick Reset:**
```bash
# Restart all services
docker-compose restart

# Or full reset
docker-compose down && docker-compose up -d
```

## 🎯 **Demo Script**

### **Opening (30 seconds)**
"Welcome to SoC Lite - a lightweight Security Operations Center that provides enterprise-grade threat detection and automated response capabilities."

### **Dashboard Overview (1 minute)**
"Here we can see our real-time security dashboard with 70 total events, 47 active alerts, and 5 blocked IP addresses. The risk distribution shows we have critical and high-severity threats that need attention."

### **Live Simulation (2 minutes)**
"Let me demonstrate how the system detects and responds to threats in real-time..."
*Run brute force scenario*
"Watch as the system detects multiple failed login attempts, escalates the risk score, and automatically blocks the attacking IP address."

### **Feature Tour (2 minutes)**
"The system includes a live event feed, alert management, and IP blocking capabilities - all with a professional cyber-themed interface designed for security operations centers."

### **Closing (30 seconds)**
"SoC Lite demonstrates how modern security monitoring can be both powerful and accessible, providing real-time threat intelligence with automated response capabilities."

---

## 🎉 **System Ready for Demo!**

The SoC Lite system is fully operational and ready to showcase enterprise-grade security monitoring capabilities with a stunning visual interface! 🛡️✨