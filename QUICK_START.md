# 🚀 SOC Lite - Quick Start Guide

## 1. 🏁 **Start the Project**

```bash
# Navigate to project directory
cd soc-lite-production

# Start all services
docker-compose up -d

# Verify services are running
docker-compose ps
```

**Expected Output:**
```
✅ Backend running on port 8000
✅ Frontend running on port 8080  
✅ Database running on port 5432
✅ Redis running on port 6379
```

## 2. 🌐 **Access the Dashboard**

Open your browser and navigate to:
- **Dashboard**: http://localhost:8080
- **API Docs**: http://localhost:8000/docs

You should see:
- Live security dashboard with real-time metrics
- Interactive charts showing threat activity
- Recent security events list

## 3. ⚔️ **Demonstrate Attacks**

### **Option A: Brute Force Attack (Recommended)**
```bash
# Activate Python environment
source venv/bin/activate

# Run interactive brute force simulation
python3 tools/attack-simulation/realtime_bruteforce_demo.py

# Choose option 1 for realistic attack
# Watch the dashboard update in real-time!
```

### **Option B: Comprehensive Attack Demo**
```bash
# Run multiple attack types
python3 tools/attack-simulation/attack_demo.py
```

### **Option C: Live Event Generation**
```bash
# Generate continuous random events
python3 generate_live_events.py
```

## 4. 📊 **Monitor Results**

**Watch the dashboard update live:**
- **Total Events** counter increases
- **Active Alerts** appear for high-risk events
- **Blocked IPs** show automatically blocked attackers
- **Charts** update with new threat data
- **Recent Events** list shows latest attacks

**Key pages to check:**
- **Dashboard** - Overview and metrics
- **Events** - Detailed event list with filtering
- **Alerts** - Security alerts and acknowledgments
- **Blocks** - Blocked IP addresses (can unblock here)

## 5. 🛑 **Stop the Project**

```bash
# Stop attack simulations (Ctrl+C in terminal)

# Stop all services
docker-compose down

# Optional: Remove all data
docker-compose down -v
```

## 🎯 **Expected Demo Flow**

1. **Start** → Dashboard shows baseline metrics
2. **Attack** → Watch counters increase in real-time
3. **Escalation** → See risk scores rise (Low → Medium → High → Critical)
4. **Blocking** → IP gets automatically blocked at critical level
5. **Alerts** → Security alerts generated for high-risk events

## ⚡ **Quick Demo (2 minutes)**

```bash
# Terminal 1: Start system
docker-compose up -d

# Terminal 2: Run attack
source venv/bin/activate
echo "2" | python3 tools/attack-simulation/realtime_bruteforce_demo.py

# Browser: Watch http://localhost:8080
# See live updates as attack progresses!

# Stop everything
docker-compose down
```

**🎉 That's it! Your SOC Lite demonstration is complete.**