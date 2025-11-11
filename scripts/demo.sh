#!/bin/bash

# SoC Lite Demo Script

set -e

echo "🎬 SoC Lite Demo Script"
echo "======================="

# Check if system is running
if ! curl -s http://localhost:8000/health > /dev/null; then
    echo "❌ Backend not running. Please start the system first:"
    echo "   ./scripts/start.sh"
    exit 1
fi

echo "✅ System is running!"
echo ""

echo "📋 Demo Scenarios:"
echo "1. Brute Force Attack"
echo "2. Suspicious Process Execution"
echo "3. Port Scan Detection"
echo "4. Mixed Security Events"
echo "5. Continuous Simulation"
echo ""

read -p "Select scenario (1-5): " choice

case $choice in
    1)
        echo "🔥 Simulating brute force attack..."
        cd demo && python simulate_events.py --scenario brute_force
        ;;
    2)
        echo "⚠️  Simulating suspicious process..."
        cd demo && python simulate_events.py --scenario suspicious_process
        ;;
    3)
        echo "🔍 Simulating port scan..."
        cd demo && python simulate_events.py --scenario port_scan
        ;;
    4)
        echo "🎲 Simulating mixed events..."
        cd demo && python simulate_events.py --scenario mixed
        ;;
    5)
        echo "🔄 Starting continuous simulation..."
        echo "Press Ctrl+C to stop"
        cd demo && python simulate_events.py --continuous
        ;;
    *)
        echo "❌ Invalid choice"
        exit 1
        ;;
esac

echo ""
echo "✅ Demo completed!"
echo "🌐 Check the dashboard: http://localhost:3000"