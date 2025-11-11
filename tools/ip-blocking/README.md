# 🚫 IP Blocking Tools

Comprehensive tools for testing, verifying, and managing the SOC Lite IP blocking system.

## 📋 Available Tools

### 🔍 `check_ip_blocking.py`
**Comprehensive IP blocking verification and testing**

**Features:**
- Check specific IP blocking status
- List all blocked IPs
- Comprehensive block verification tests
- Bypass attempt testing
- Interactive IP checking

**Usage:**
```bash
# Check specific IP
python3 check_ip_blocking.py --ip 192.168.1.100

# List all blocked IPs
python3 check_ip_blocking.py --list

# Comprehensive test
python3 check_ip_blocking.py --test 192.168.1.100

# Interactive mode
python3 check_ip_blocking.py --interactive
```

**Verification Tests:**
- Database block status check
- API access testing
- Bypass attempt simulation
- Enforcement validation

---

### 🧪 `test_real_ip_blocking.py`
**Real IP blocking enforcement testing**

**Features:**
- Tests actual client IP blocking
- Temporary IP blocking/unblocking
- Access control verification
- End-to-end blocking workflow

**Usage:**
```bash
python3 test_real_ip_blocking.py
```

**Test Workflow:**
1. **Block Client IP** - Temporarily blocks your actual IP
2. **Test Access** - Verifies blocking enforcement (403 Forbidden)
3. **Test Endpoints** - Checks which endpoints remain accessible
4. **Unblock IP** - Removes the temporary block
5. **Verify Restoration** - Confirms access is restored

**⚠️ Warning:** This tool temporarily blocks your IP address!

---

### 📊 `ip_blocking_summary.py`
**Complete IP blocking system overview and documentation**

**Features:**
- System architecture explanation
- Current blocking status
- Technical implementation details
- Usage guidelines and best practices

**Usage:**
```bash
python3 ip_blocking_summary.py
```

**Information Provided:**
- How IP blocking works
- Blocking triggers and thresholds
- Enforcement levels and responses
- Current system status
- Testing and verification guidance

## 🎯 How IP Blocking Works

### Detection Process:
1. **Event Analysis** - System analyzes security events for patterns
2. **Risk Scoring** - Events receive risk scores based on severity
3. **Threshold Monitoring** - Risk scores trigger different responses
4. **Automatic Blocking** - High-risk IPs are automatically blocked

### Risk Thresholds:
- **🟢 Low (0-30)**: Event logged only
- **🟡 Medium (31-60)**: Security alert generated  
- **🟠 High (61-99)**: IP auto-blocked for 60 seconds
- **🔴 Critical (100+)**: IP permanently blocked

### Blocking Triggers:
- **Brute Force**: 5+ failed logins in 1 minute
- **Port Scanning**: 10+ ports scanned in 30 seconds
- **Repeated Attacks**: 3+ similar events in 5 minutes
- **Critical Events**: Single high-severity events

## 🔧 Technical Implementation

### Client IP Detection:
```
X-Forwarded-For Header → X-Real-IP Header → Direct Connection IP
```

### Database Schema:
- **BlockedIP Table** - Stores blocking information
- **Active/Inactive Status** - Tracks current block state
- **Temporary/Permanent** - Block duration management
- **Auto-Unblock Scheduling** - Redis-based expiration

### API Enforcement:
- **Events Endpoint** - Blocks event submission from blocked IPs
- **403 Forbidden Response** - Clear blocking indication
- **Selective Blocking** - Health/stats endpoints remain accessible

## 🧪 Testing Scenarios

### Scenario 1: Check Blocked IP Status
```bash
python3 check_ip_blocking.py --ip 192.168.1.100
```
**Expected Result:** Shows if IP is blocked and blocking details

### Scenario 2: Comprehensive Verification
```bash
python3 check_ip_blocking.py --test 192.168.1.100
```
**Expected Result:** 
- ✅ Database Status: BLOCKED
- ❌ Access Control: INEFFECTIVE (for simulated IPs)
- ⚠️ Bypass Tests: Results vary by IP type

### Scenario 3: Real IP Blocking Test
```bash
python3 test_real_ip_blocking.py
```
**Expected Result:**
- ✅ IP Blocking: SUCCESS
- ✅ Access Control: EFFECTIVE  
- ✅ IP Unblocking: SUCCESS
- ✅ Access Restoration: SUCCESS

## 📊 Understanding Results

### Simulated vs. Real IPs:
- **Simulated IPs** (192.168.1.100): Used in event data, not blocked at network level
- **Real Client IPs** (192.168.65.1): Actual request source, properly blocked

### Why Simulated IPs Aren't Blocked:
- **Security Design**: Prevents IP spoofing attacks
- **Event Analysis**: Source IPs in events are for logging/analysis
- **Network Enforcement**: Only actual client IPs are blocked

### Proper Blocking Behavior:
- ✅ Real client making requests gets blocked
- ✅ Blocked clients receive 403 Forbidden
- ✅ Event source IPs are tracked for analysis
- ✅ No spoofing-based bypass possible

## 🔍 Troubleshooting

### Common Issues:
1. **"IP not blocked"** - Check if using real client IP vs. simulated IP
2. **"Access still works"** - Verify you're testing the correct IP address
3. **"Bypass successful"** - Normal for simulated IPs, security feature

### Verification Steps:
1. Use `test_real_ip_blocking.py` for actual enforcement testing
2. Check Docker network IPs (192.168.65.x) for real client IPs
3. Verify blocking in database vs. network enforcement
4. Test with actual network requests, not simulated events

## 📈 Best Practices

- Use real IP blocking tests for security validation
- Monitor both simulated and real IP activities
- Understand the difference between event logging and network blocking
- Test blocking enforcement regularly
- Document blocking policies and procedures