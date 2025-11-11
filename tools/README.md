# 🛠️ SOC Lite Testing & Demo Tools

This directory contains various tools for testing, demonstrating, and monitoring the SOC Lite system.

## 📁 Directory Structure

### 🚨 **attack-simulation/**
Tools for simulating various cyber attacks to test SOC detection capabilities:
- `realtime_bruteforce_demo.py` - Interactive brute force attack simulator
- `attack_demo.py` - Comprehensive attack demonstration script

### 📊 **monitoring/**
Real-time monitoring and network analysis tools:
- `monitor_attacks.py` - Live security event monitoring dashboard
- `network_monitor.py` - Real network traffic monitoring and attack detection

### 🚫 **ip-blocking/**
IP blocking system testing and verification tools:
- `check_ip_blocking.py` - Comprehensive IP blocking verification
- `test_real_ip_blocking.py` - Real IP blocking enforcement testing
- `ip_blocking_summary.py` - Complete IP blocking system overview

## 🚀 Quick Start

### Run Attack Simulations
```bash
# Interactive brute force demo
python3 tools/attack-simulation/realtime_bruteforce_demo.py

# Comprehensive attack demo
python3 tools/attack-simulation/attack_demo.py
```

### Monitor Security Events
```bash
# Live attack monitoring
python3 tools/monitoring/monitor_attacks.py

# Network traffic monitoring
python3 tools/monitoring/network_monitor.py
```

### Test IP Blocking
```bash
# Check IP blocking status
python3 tools/ip-blocking/check_ip_blocking.py

# Test real IP blocking
python3 tools/ip-blocking/test_real_ip_blocking.py

# View system summary
python3 tools/ip-blocking/ip_blocking_summary.py
```

## 📋 Prerequisites

- SOC Lite system running (docker-compose up -d)
- Python 3.11+ with aiohttp, asyncio
- Network access to localhost:8000 (backend) and localhost:3000 (frontend)

## 🎯 Use Cases

- **Security Testing**: Validate SOC detection capabilities
- **Demo Presentations**: Showcase real-time threat detection
- **System Verification**: Confirm IP blocking and monitoring works
- **Training**: Learn how SOC systems detect and respond to threats