#!/bin/bash

echo "🚀 SOC Lite Complete System Test"
echo "=================================================="

# Test Backend API
echo ""
echo "🔍 Testing Backend API..."

# Test Events API
echo -n "Events API: "
if curl -s -f http://localhost:8000/api/events/ > /dev/null; then
    event_count=$(curl -s http://localhost:8000/api/events/ | jq length 2>/dev/null || echo "N/A")
    echo "✅ Working ($event_count events)"
else
    echo "❌ Failed"
fi

# Test Alerts API
echo -n "Alerts API: "
if curl -s -f http://localhost:8000/api/alerts/ > /dev/null; then
    echo "✅ Working"
else
    echo "❌ Failed"
fi

# Test Blocks API
echo -n "Blocks API: "
if curl -s -f http://localhost:8000/api/blocks/ > /dev/null; then
    echo "✅ Working"
else
    echo "❌ Failed"
fi

# Test System Status API
echo -n "System Status API: "
if curl -s -f http://localhost:8000/api/system/status/ > /dev/null; then
    echo "✅ Working"
else
    echo "❌ Failed"
fi

# Test Frontend
echo ""
echo "🌐 Testing Frontend..."
echo -n "Frontend: "
if curl -s -f http://localhost:3000 > /dev/null; then
    if curl -s http://localhost:3000 | grep -q "SOC Lite"; then
        echo "✅ Working (SOC Lite detected)"
    else
        echo "⚠️  Accessible but missing SOC Lite branding"
    fi
else
    echo "❌ Failed"
fi

# Create Test Event
echo ""
echo "📝 Creating Test Event..."
echo -n "Test Event: "
if curl -s -X POST http://localhost:8000/api/events/ \
   -H "Content-Type: application/json" \
   -d '{
     "event_type": "system_test",
     "source_ip": "127.0.0.1",
     "username": "test_user",
     "risk_score": 25,
     "severity": "low",
     "raw_data": "System test event created"
   }' > /dev/null; then
    echo "✅ Created successfully"
else
    echo "❌ Failed to create"
fi

echo ""
echo "=================================================="
echo "🎉 System Test Complete!"
echo ""
echo "📊 Access your SOC Lite dashboard at:"
echo "   Frontend: http://localhost:3000"
echo "   Backend API: http://localhost:8000/api/"
echo ""
echo "🔧 Available Pages:"
echo "   • Dashboard: Real-time security overview"
echo "   • Events: Security event monitoring"
echo "   • Alerts: Alert management"
echo "   • Blocks: IP blocking management"
echo "   • System: System health monitoring"
echo "   • Reports: Security reports"