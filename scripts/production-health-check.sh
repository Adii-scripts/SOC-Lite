#!/bin/bash

# SoC Lite Production Health Check Script

echo "🏥 SoC Lite Production Health Check"
echo "==================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Health check results
OVERALL_HEALTH=0

check_service() {
    local service_name=$1
    local url=$2
    local expected_status=${3:-200}
    
    echo -n "Checking $service_name... "
    
    if curl -s -o /dev/null -w "%{http_code}" "$url" | grep -q "$expected_status"; then
        echo -e "${GREEN}✅ Healthy${NC}"
        return 0
    else
        echo -e "${RED}❌ Unhealthy${NC}"
        OVERALL_HEALTH=1
        return 1
    fi
}

check_docker_service() {
    local service_name=$1
    
    echo -n "Checking Docker service $service_name... "
    
    if docker-compose -f docker-compose.prod.yml ps | grep -q "$service_name.*Up"; then
        echo -e "${GREEN}✅ Running${NC}"
        return 0
    else
        echo -e "${RED}❌ Not running${NC}"
        OVERALL_HEALTH=1
        return 1
    fi
}

check_port() {
    local service_name=$1
    local port=$2
    
    echo -n "Checking $service_name port $port... "
    
    if nc -z localhost $port 2>/dev/null; then
        echo -e "${GREEN}✅ Open${NC}"
        return 0
    else
        echo -e "${RED}❌ Closed${NC}"
        OVERALL_HEALTH=1
        return 1
    fi
}

# Check Docker services
echo "🐳 Docker Services:"
check_docker_service "postgres"
check_docker_service "redis"
check_docker_service "backend"
check_docker_service "frontend"
check_docker_service "agent"

echo ""

# Check service endpoints
echo "🌐 Service Endpoints:"
check_service "Backend API" "http://localhost:8000/health"
check_service "Frontend" "http://localhost:80" "200\|301\|302"
check_service "Agent Health" "http://localhost:8001/health"

echo ""

# Check ports
echo "🔌 Port Connectivity:"
check_port "PostgreSQL" 5432
check_port "Redis" 6379
check_port "Backend" 8000
check_port "Frontend HTTP" 80
check_port "Frontend HTTPS" 443
check_port "Agent" 8001
check_port "Grafana" 3001
check_port "Kibana" 5601
check_port "Prometheus" 9090
check_port "Elasticsearch" 9200

echo ""

# Check system resources
echo "💻 System Resources:"

# Memory usage
MEMORY_USAGE=$(free | grep Mem | awk '{printf "%.1f", $3/$2 * 100.0}')
echo -n "Memory usage: ${MEMORY_USAGE}% "
if (( $(echo "$MEMORY_USAGE > 90" | bc -l) )); then
    echo -e "${RED}❌ High${NC}"
    OVERALL_HEALTH=1
elif (( $(echo "$MEMORY_USAGE > 75" | bc -l) )); then
    echo -e "${YELLOW}⚠️ Moderate${NC}"
else
    echo -e "${GREEN}✅ Normal${NC}"
fi

# Disk usage
DISK_USAGE=$(df / | tail -1 | awk '{print $5}' | sed 's/%//')
echo -n "Disk usage: ${DISK_USAGE}% "
if [[ $DISK_USAGE -gt 90 ]]; then
    echo -e "${RED}❌ High${NC}"
    OVERALL_HEALTH=1
elif [[ $DISK_USAGE -gt 75 ]]; then
    echo -e "${YELLOW}⚠️ Moderate${NC}"
else
    echo -e "${GREEN}✅ Normal${NC}"
fi

# CPU load
CPU_LOAD=$(uptime | awk -F'load average:' '{print $2}' | awk '{print $1}' | sed 's/,//')
echo -n "CPU load: $CPU_LOAD "
if (( $(echo "$CPU_LOAD > 4.0" | bc -l) )); then
    echo -e "${RED}❌ High${NC}"
    OVERALL_HEALTH=1
elif (( $(echo "$CPU_LOAD > 2.0" | bc -l) )); then
    echo -e "${YELLOW}⚠️ Moderate${NC}"
else
    echo -e "${GREEN}✅ Normal${NC}"
fi

echo ""

# Check logs for errors
echo "📋 Recent Logs:"

# Check for critical errors in logs
if docker-compose -f docker-compose.prod.yml logs --tail=100 | grep -i "error\|critical\|fatal" | head -5; then
    echo -e "${YELLOW}⚠️ Recent errors found in logs${NC}"
else
    echo -e "${GREEN}✅ No critical errors in recent logs${NC}"
fi

echo ""

# Check database connectivity
echo "🗄️ Database Connectivity:"
if docker-compose -f docker-compose.prod.yml exec -T postgres pg_isready -U soc_user -d soc_lite_prod >/dev/null 2>&1; then
    echo -e "${GREEN}✅ PostgreSQL connection successful${NC}"
else
    echo -e "${RED}❌ PostgreSQL connection failed${NC}"
    OVERALL_HEALTH=1
fi

if docker-compose -f docker-compose.prod.yml exec -T redis redis-cli ping >/dev/null 2>&1; then
    echo -e "${GREEN}✅ Redis connection successful${NC}"
else
    echo -e "${RED}❌ Redis connection failed${NC}"
    OVERALL_HEALTH=1
fi

echo ""

# Check security monitoring
echo "🛡️ Security Monitoring:"

# Check if agent is processing events
AGENT_METRICS=$(curl -s http://localhost:8001/metrics 2>/dev/null || echo "")
if echo "$AGENT_METRICS" | grep -q "packets_processed"; then
    echo -e "${GREEN}✅ Agent is processing network packets${NC}"
else
    echo -e "${YELLOW}⚠️ Agent metrics not available${NC}"
fi

# Check recent events
RECENT_EVENTS=$(curl -s http://localhost:8000/api/events/stats 2>/dev/null | jq -r '.total_events // 0' 2>/dev/null || echo "0")
echo "Recent events processed: $RECENT_EVENTS"

echo ""

# Performance metrics
echo "📊 Performance Metrics:"

# API response time
API_RESPONSE_TIME=$(curl -o /dev/null -s -w "%{time_total}" http://localhost:8000/health 2>/dev/null || echo "N/A")
echo "API response time: ${API_RESPONSE_TIME}s"

# Database query time
DB_QUERY_TIME=$(docker-compose -f docker-compose.prod.yml exec -T postgres psql -U soc_user -d soc_lite_prod -c "SELECT 1;" -t 2>/dev/null | wc -l || echo "0")
if [[ $DB_QUERY_TIME -gt 0 ]]; then
    echo -e "${GREEN}✅ Database queries responding${NC}"
else
    echo -e "${RED}❌ Database queries failing${NC}"
    OVERALL_HEALTH=1
fi

echo ""

# Security checks
echo "🔒 Security Status:"

# Check if running as root (should not be in production)
if [[ $EUID -eq 0 ]]; then
    echo -e "${YELLOW}⚠️ Running health check as root${NC}"
else
    echo -e "${GREEN}✅ Running as non-root user${NC}"
fi

# Check SSL certificate
if openssl x509 -in ssl/server.crt -noout -dates >/dev/null 2>&1; then
    CERT_EXPIRY=$(openssl x509 -in ssl/server.crt -noout -enddate | cut -d= -f2)
    echo "SSL certificate expires: $CERT_EXPIRY"
else
    echo -e "${YELLOW}⚠️ SSL certificate not found or invalid${NC}"
fi

echo ""

# Final health status
echo "🏥 Overall Health Status:"
if [[ $OVERALL_HEALTH -eq 0 ]]; then
    echo -e "${GREEN}✅ SoC Lite Production is HEALTHY${NC}"
    echo ""
    echo "🌐 Access Points:"
    echo "• Dashboard: https://localhost"
    echo "• Grafana: http://localhost:3001"
    echo "• Kibana: http://localhost:5601"
    echo "• Prometheus: http://localhost:9090"
    echo ""
    exit 0
else
    echo -e "${RED}❌ SoC Lite Production has ISSUES${NC}"
    echo ""
    echo "🔧 Troubleshooting:"
    echo "• Check service logs: docker-compose -f docker-compose.prod.yml logs"
    echo "• Restart services: docker-compose -f docker-compose.prod.yml restart"
    echo "• Check system resources and free up space if needed"
    echo "• Verify network connectivity and firewall rules"
    echo ""
    exit 1
fi