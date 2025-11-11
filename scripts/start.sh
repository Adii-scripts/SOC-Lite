#!/bin/bash

# SoC Lite Startup Script

set -e

echo "🚀 Starting SoC Lite System..."

# Check if Docker is available
if command -v docker-compose &> /dev/null; then
    echo "📦 Using Docker Compose..."
    docker-compose up -d
    
    echo "⏳ Waiting for services to start..."
    sleep 10
    
    echo "🔍 Checking service health..."
    curl -s http://localhost:8000/health || echo "⚠️  Backend not ready yet"
    
    echo "✅ SoC Lite is starting up!"
    echo "🌐 Dashboard: http://localhost:3000"
    echo "📡 API: http://localhost:8000"
    echo "📚 API Docs: http://localhost:8000/docs"
    
else
    echo "❌ Docker Compose not found. Please install Docker first."
    exit 1
fi