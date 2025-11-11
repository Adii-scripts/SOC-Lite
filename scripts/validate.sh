#!/bin/bash

# SoC Lite Project Validation Script

set -e

echo "🔍 SoC Lite Project Validation"
echo "=============================="

# Check project structure
echo "📁 Checking project structure..."

required_dirs=(
    "backend"
    "frontend" 
    "agent"
    "demo"
    "docs"
    "scripts"
)

for dir in "${required_dirs[@]}"; do
    if [ -d "$dir" ]; then
        echo "✅ $dir/ exists"
    else
        echo "❌ $dir/ missing"
        exit 1
    fi
done

# Check key files
echo ""
echo "📄 Checking key files..."

required_files=(
    "docker-compose.yml"
    "README.md"
    "LICENSE"
    "Makefile"
    ".gitignore"
    ".env.example"
    "backend/main.py"
    "backend/requirements.txt"
    "frontend/package.json"
    "frontend/src/App.jsx"
    "agent/main.py"
    "agent/requirements.txt"
    "demo/simulate_events.py"
)

for file in "${required_files[@]}"; do
    if [ -f "$file" ]; then
        echo "✅ $file exists"
    else
        echo "❌ $file missing"
        exit 1
    fi
done

# Check Python syntax
echo ""
echo "🐍 Checking Python syntax..."

python_files=(
    "backend/main.py"
    "agent/main.py"
    "demo/simulate_events.py"
)

for file in "${python_files[@]}"; do
    if python3 -m py_compile "$file" 2>/dev/null; then
        echo "✅ $file syntax OK"
    else
        echo "❌ $file syntax error"
        exit 1
    fi
done

# Check if Docker Compose is valid
echo ""
echo "🐳 Checking Docker Compose..."

if docker-compose config > /dev/null 2>&1; then
    echo "✅ docker-compose.yml is valid"
else
    echo "❌ docker-compose.yml has errors"
    exit 1
fi

# Check package.json
echo ""
echo "📦 Checking package.json..."

if cd frontend && npm list --depth=0 > /dev/null 2>&1; then
    echo "✅ package.json dependencies OK"
    cd ..
else
    echo "⚠️  package.json may have dependency issues (run npm install)"
    cd ..
fi

echo ""
echo "🎉 Project validation completed successfully!"
echo ""
echo "🚀 Ready to start:"
echo "   ./scripts/start.sh"
echo ""
echo "🎬 Ready to demo:"
echo "   ./scripts/demo.sh"