# 🚀 Quick Start Guide

## 🎯 Most Common Use Cases

### 1. **Demo Brute Force Detection** (Most Popular)
```bash
python3 attack-simulation/realtime_bruteforce_demo.py
```
- Interactive brute force simulation
- Real-time risk score escalation  
- Automatic IP blocking demonstration
- Perfect for presentations and demos

### 2. **Monitor Live Security Events**
```bash
python3 monitoring/monitor_attacks.py
```
- Real-time event dashboard
- Color-coded severity levels
- Live threat monitoring
- Great for ongoing security monitoring

### 3. **Verify IP Blocking Works**
```bash
python3 ip-blocking/check_ip_blocking.py --interactive
```
- Check any IP's blocking status
- Comprehensive blocking verification
- Interactive IP testing
- Essential for security validation

### 4. **Test Real IP Blocking Enforcement**
```bash
python3 ip-blocking/test_real_ip_blocking.py
```
- Tests actual network-level blocking
- Temporary IP blocking/unblocking
- End-to-end enforcement verification
- ⚠️ **Warning**: Temporarily blocks your IP!

## 🎬 Demo Workflow (Recommended)

### Step 1: Start Monitoring
```bash
# Terminal 1: Live event monitoring
python3 monitoring/monitor_attacks.py
# Choose option 1 for live monitoring
```

### Step 2: Open Dashboard
```bash
# Open in browser
http://localhost:3000
```

### Step 3: Run Attack Simulation
```bash
# Terminal 2: Brute force attack
python3 attack-simulation/realtime_bruteforce_demo.py
# Choose option 1 for realistic attack
```

### Step 4: Watch Detection
- Monitor Terminal 1 for real-time events
- Watch Dashboard for visual updates
- Observe risk score escalation
- See automatic IP blocking

### Step 5: Verify Blocking
```bash
# Terminal 3: Check blocking status
python3 ip-blocking/check_ip_blocking.py --list
```

## 📊 Expected Results

### Brute Force Attack Progression:
```
Attempt #1: password    → 🟢 LOW     (Risk: 20)
Attempt #2: 123456      → 🟢 LOW     (Risk: 20)  
Attempt #3: admin       → 🟡 MEDIUM  (Risk: 45)  ← Alert generated
Attempt #4: password123 → 🟠 HIGH    (Risk: 70)  ← Auto-block warning
Attempt #5: root        → 🟠 HIGH    (Risk: 70)  ← Auto-block warning
Attempt #6: qwerty      → 🔴 CRITICAL(Risk: 110) ← IP permanently blocked
```

### System Response:
- **Real-time alerts** appear in monitoring terminal
- **Dashboard updates** show new events and blocks
- **IP blocking** prevents further attacks
- **WebSocket notifications** provide instant feedback

## 🔧 Prerequisites

1. **SOC System Running:**
   ```bash
   docker-compose up -d
   ```

2. **Services Healthy:**
   ```bash
   curl http://localhost:8000/health
   # Should return: {"status":"healthy"}
   ```

3. **Python Dependencies:**
   ```bash
   pip install aiohttp asyncio
   ```

## 🎯 Tool Selection Guide

| Use Case | Tool | Description |
|----------|------|-------------|
| **Demo/Presentation** | `attack-simulation/realtime_bruteforce_demo.py` | Interactive, visual, perfect for demos |
| **Security Testing** | `attack-simulation/attack_demo.py` | Comprehensive multi-vector attacks |
| **Live Monitoring** | `monitoring/monitor_attacks.py` | Real-time security event dashboard |
| **Network Analysis** | `monitoring/network_monitor.py` | Actual network traffic monitoring |
| **Block Verification** | `ip-blocking/check_ip_blocking.py` | Check and verify IP blocking status |
| **Enforcement Testing** | `ip-blocking/test_real_ip_blocking.py` | Test actual blocking enforcement |
| **System Overview** | `ip-blocking/ip_blocking_summary.py` | Complete system documentation |

## 🚨 Important Notes

- **Simulated vs Real IPs**: Attack simulations use fake IPs (192.168.1.100) for event data, but real client IPs (192.168.65.1) for network requests
- **IP Blocking Scope**: Only actual client IPs making requests are blocked, not simulated source IPs in event data
- **Security Design**: This prevents IP spoofing attacks and ensures proper enforcement
- **Testing Environment**: All tools are designed for testing and demonstration purposes