# 📁 SOC Lite Directory Structure

## 🏗️ **Project Layout**

```
soc-lite-production/
├── 🖥️  backend/                 # FastAPI backend server
│   ├── routes/                  # API route handlers
│   ├── services/                # Business logic services
│   ├── middleware/              # Custom middleware
│   ├── models.py                # Database models
│   ├── schemas.py               # Pydantic schemas
│   ├── database.py              # Database configuration
│   └── main.py                  # FastAPI application entry
│
├── 🌐 frontend/                 # React + TypeScript frontend
│   ├── src/
│   │   ├── components/          # Reusable UI components
│   │   ├── pages/               # Page components
│   │   ├── hooks/               # Custom React hooks
│   │   └── lib/                 # Utility libraries
│   ├── public/                  # Static assets
│   └── package.json             # Frontend dependencies
│
├── 🤖 agent/                    # Security monitoring agent
│   ├── monitors/                # Security monitors
│   ├── communication/           # Agent communication
│   ├── utils/                   # Utility functions
│   └── main.py                  # Agent entry point
│
├── 🛠️  tools/                   # Testing and demo tools
│   ├── attack-simulation/       # Attack simulation scripts
│   ├── monitoring/              # Live monitoring tools
│   └── ip-blocking/             # IP blocking utilities
│
├── 📚 docs/                     # Documentation
│   ├── ARCHITECTURE.md          # System architecture
│   └── SETUP.md                 # Setup instructions
│
├── 🚀 deployment-docs/          # Deployment guides
│   ├── DEPLOYMENT.md            # Production deployment
│   ├── PRODUCTION_DEPLOYMENT.md # Production setup
│   └── DEMO_GUIDE.md            # Demo instructions
│
├── 📜 scripts/                  # Utility scripts
│   ├── start.sh                 # Start all services
│   ├── demo.sh                  # Demo setup
│   └── validate.sh              # System validation
│
├── 🐳 docker-compose.yml        # Development environment
├── 🐳 docker-compose.prod.yml   # Production environment
├── 📋 Makefile                  # Build automation
├── 📄 README.md                 # Project overview
└── 📊 FINAL_STATUS.md           # Current system status
```

## 🎯 **Key Components**

### **Backend (FastAPI)**
- **API Server**: RESTful API for security events, alerts, and blocks
- **Database**: PostgreSQL with async SQLAlchemy
- **Real-time**: WebSocket support for live updates
- **Security**: IP blocking, risk scoring, alert generation

### **Frontend (React + TypeScript)**
- **Dashboard**: Real-time security monitoring interface
- **Pages**: Events, Alerts, Blocks, System, Reports
- **Components**: Professional UI with Tailwind CSS + shadcn/ui
- **Charts**: Interactive data visualization with Chart.js

### **Agent (Python)**
- **Monitoring**: Network traffic, process execution, file access
- **Detection**: Brute force, port scans, suspicious activity
- **Communication**: Real-time event reporting to backend

### **Tools**
- **Attack Simulation**: Realistic attack scenarios for testing
- **Monitoring**: Live security event monitoring
- **IP Blocking**: Comprehensive blocking system testing

## 🚀 **Quick Start**

```bash
# Start all services
docker-compose up -d

# Access the dashboard
open http://localhost:8080

# Run attack simulations
python3 tools/attack-simulation/realtime_bruteforce_demo.py
```

## 📊 **Current Status**

- ✅ **Backend**: Fully operational with all APIs
- ✅ **Frontend**: Modern React dashboard with live updates
- ✅ **Database**: PostgreSQL with 7000+ security events
- ✅ **Monitoring**: Real-time threat detection and alerting
- ✅ **IP Blocking**: Automatic and manual IP blocking system
- ✅ **Attack Simulation**: Comprehensive testing tools

**System is production-ready and fully functional!** 🎉