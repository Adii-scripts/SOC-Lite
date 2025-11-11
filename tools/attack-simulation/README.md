# 🚨 Attack Simulation Tools

Tools for simulating various cyber attacks to test and demonstrate SOC Lite's detection capabilities.

## 📋 Available Tools

### 🔐 `realtime_bruteforce_demo.py`
**Interactive brute force attack simulator**

**Features:**
- Simulates realistic brute force login attempts
- Shows real-time risk score escalation
- Demonstrates automatic IP blocking
- Interactive attack scenarios

**Usage:**
```bash
python3 realtime_bruteforce_demo.py
```

**Attack Types:**
1. **Realistic Brute Force** - Slower attack with common passwords
2. **Rapid Attack** - Fast attack triggering quick detection
3. **Custom Attack** - Manual control over each attempt

**Expected Results:**
- Risk scores escalate from 20 → 45 → 70 → 100+
- Automatic IP blocking after 6 attempts
- Real-time alerts and notifications

---

### 🌐 `attack_demo.py`
**Comprehensive multi-vector attack demonstration**

**Features:**
- Port scanning attacks
- Connection flooding
- Web-based attacks (SQL injection, XSS)
- Network reconnaissance
- Process-based threats

**Usage:**
```bash
python3 attack_demo.py
```

**Attack Scenarios:**
- **Port Scan Attack** - nmap-style port scanning
- **Connection Flood** - DDoS simulation
- **Web Attacks** - Application-layer threats
- **Brute Force** - Authentication attacks

## 🎯 How to Use

1. **Start SOC System:**
   ```bash
   cd ../..
   docker-compose up -d
   ```

2. **Open Dashboard:**
   - Visit http://localhost:3000
   - Monitor real-time events

3. **Run Attack Simulation:**
   ```bash
   python3 realtime_bruteforce_demo.py
   ```

4. **Watch Detection:**
   - Events appear instantly on dashboard
   - Risk scores escalate automatically
   - IPs get blocked when thresholds reached

## 📊 Expected Behavior

### Risk Score Progression:
- **Attempt 1-2**: 🟢 Low (20 pts each)
- **Attempt 3**: 🟡 Medium (45 pts) - Alert generated
- **Attempt 4-5**: 🟠 High (70 pts) - Auto-block warning
- **Attempt 6+**: 🔴 Critical (100+ pts) - Permanent block

### System Response:
- **Real-time alerts** via WebSocket
- **Automatic IP blocking** for high-risk IPs
- **Dashboard updates** showing threat progression
- **Forensic logging** of all attack attempts

## 🔍 Monitoring Results

Use these tools to monitor attack results:
- `../monitoring/monitor_attacks.py` - Live event monitoring
- `../ip-blocking/check_ip_blocking.py` - Verify IP blocks
- Dashboard at http://localhost:3000 - Visual monitoring

## ⚠️ Important Notes

- These tools simulate attacks for **testing purposes only**
- Use only on systems you own or have permission to test
- Attacks may trigger real security alerts in production environments
- Some attacks may temporarily block your IP address