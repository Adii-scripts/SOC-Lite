# SOC Lite Agent Installation Script for Windows
# Usage: Run as Administrator in PowerShell
# Set-ExecutionPolicy Bypass -Scope Process; iex ((New-Object System.Net.WebClient).DownloadString('https://your-server.com/install-agent.ps1'))

param(
    [string]$SOCServerURL = "http://192.168.1.100:8000"
)

# Check if running as Administrator
if (-NOT ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole] "Administrator")) {
    Write-Host "❌ This script must be run as Administrator" -ForegroundColor Red
    Write-Host "Right-click PowerShell and select 'Run as Administrator'" -ForegroundColor Yellow
    exit 1
}

Write-Host "🛡️  Installing SOC Lite Security Agent for Windows..." -ForegroundColor Green
Write-Host "📡 SOC Server: $SOCServerURL" -ForegroundColor Cyan

# Configuration
$AgentDir = "C:\Program Files\SOC-Agent"
$ServiceName = "SOCLiteAgent"
$ServiceDisplayName = "SOC Lite Security Agent"

# Create agent directory
Write-Host "📁 Creating agent directory..." -ForegroundColor Yellow
New-Item -ItemType Directory -Force -Path $AgentDir | Out-Null

# Check if Python is installed
Write-Host "🐍 Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ Found Python: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "📦 Python not found. Installing Python..." -ForegroundColor Yellow
    
    # Download and install Python
    $pythonUrl = "https://www.python.org/ftp/python/3.11.0/python-3.11.0-amd64.exe"
    $pythonInstaller = "$env:TEMP\python-installer.exe"
    
    Invoke-WebRequest -Uri $pythonUrl -OutFile $pythonInstaller
    Start-Process -FilePath $pythonInstaller -ArgumentList "/quiet InstallAllUsers=1 PrependPath=1" -Wait
    
    # Refresh PATH
    $env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")
    
    Write-Host "✅ Python installed successfully" -ForegroundColor Green
}

# Download agent script
Write-Host "⬇️  Downloading agent..." -ForegroundColor Yellow
$agentScript = @"
#!/usr/bin/env python3
"""
SOC Lite Windows Agent
"""

import asyncio
import aiohttp
import json
import psutil
import platform
import socket
import subprocess
import time
from datetime import datetime
import logging
import os
import sys
import win32evtlog
import win32evtlogutil
import win32con

# Configuration
SOC_SERVER_URL = os.getenv('SOC_SERVER_URL', '$SOCServerURL')
AGENT_ID = socket.gethostname()
CHECK_INTERVAL = 30
LOG_FILE = 'C:\\soc-agent.log'

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class WindowsSOCAgent:
    def __init__(self):
        self.session = None
        self.system_info = self.get_system_info()
        
    async def start(self):
        self.session = aiohttp.ClientSession()
        logger.info(f"Windows SOC Agent started on {AGENT_ID}")
        
        await asyncio.gather(
            self.monitor_system_health(),
            self.monitor_windows_events(),
            self.monitor_processes(),
            self.send_periodic_heartbeat()
        )
        
    def get_system_info(self):
        return {
            'hostname': socket.gethostname(),
            'platform': platform.system(),
            'platform_version': platform.version(),
            'cpu_count': psutil.cpu_count(),
            'memory_total': psutil.virtual_memory().total,
            'ip_address': self.get_local_ip()
        }
        
    def get_local_ip(self):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except:
            return "127.0.0.1"
            
    async def send_event(self, event_data):
        try:
            event_data.update({
                'agent_id': AGENT_ID,
                'agent_ip': self.system_info['ip_address'],
                'timestamp': datetime.utcnow().isoformat(),
                'source_ip': self.system_info['ip_address']
            })
            
            url = f"{SOC_SERVER_URL}/api/events/"
            async with self.session.post(url, json=event_data, timeout=10) as response:
                if response.status == 200:
                    logger.debug(f"Event sent: {event_data['event_type']}")
                    return True
                else:
                    logger.warning(f"Failed to send event: {response.status}")
                    return False
        except Exception as e:
            logger.error(f"Error sending event: {e}")
            return False
            
    async def monitor_system_health(self):
        while True:
            try:
                # Monitor CPU, memory, disk
                cpu_percent = psutil.cpu_percent(interval=1)
                memory = psutil.virtual_memory()
                disk = psutil.disk_usage('C:')
                
                if cpu_percent > 90:
                    await self.send_event({
                        'event_type': 'high_cpu_usage',
                        'cpu_percent': cpu_percent,
                        'raw_data': f"High CPU usage: {cpu_percent}%"
                    })
                
                if memory.percent > 90:
                    await self.send_event({
                        'event_type': 'high_memory_usage',
                        'memory_percent': memory.percent,
                        'raw_data': f"High memory usage: {memory.percent}%"
                    })
                    
                await asyncio.sleep(60)
            except Exception as e:
                logger.error(f"Error monitoring system health: {e}")
                await asyncio.sleep(60)
                
    async def monitor_windows_events(self):
        while True:
            try:
                # Monitor Windows Security Event Log
                hand = win32evtlog.OpenEventLog(None, "Security")
                
                # Read recent events
                events = win32evtlog.ReadEventLog(hand, 
                    win32evtlog.EVENTLOG_BACKWARDS_READ | win32evtlog.EVENTLOG_SEQUENTIAL_READ, 0)
                
                for event in events[:10]:  # Check last 10 events
                    if event.EventID == 4625:  # Failed logon
                        await self.send_event({
                            'event_type': 'failed_login',
                            'event_id': event.EventID,
                            'raw_data': f"Windows failed login event: {event.StringInserts}"
                        })
                    elif event.EventID == 4624:  # Successful logon
                        # Only alert for non-system accounts
                        if event.StringInserts and len(event.StringInserts) > 5:
                            username = event.StringInserts[5]
                            if username not in ['SYSTEM', 'LOCAL SERVICE', 'NETWORK SERVICE']:
                                await self.send_event({
                                    'event_type': 'successful_login',
                                    'username': username,
                                    'raw_data': f"Windows successful login: {username}"
                                })
                
                win32evtlog.CloseEventLog(hand)
                await asyncio.sleep(30)
                
            except Exception as e:
                logger.error(f"Error monitoring Windows events: {e}")
                await asyncio.sleep(30)
                
    async def monitor_processes(self):
        suspicious_processes = ['nmap.exe', 'nc.exe', 'netcat.exe', 'psexec.exe']
        
        while True:
            try:
                for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
                    try:
                        proc_name = proc.info['name'].lower()
                        
                        if any(susp in proc_name for susp in suspicious_processes):
                            await self.send_event({
                                'event_type': 'suspicious_process',
                                'process_name': proc.info['name'],
                                'command_line': ' '.join(proc.info['cmdline'] or [])[:200],
                                'raw_data': f"Suspicious process: {proc.info['name']}"
                            })
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        continue
                        
                await asyncio.sleep(60)
            except Exception as e:
                logger.error(f"Error monitoring processes: {e}")
                await asyncio.sleep(60)
                
    async def send_periodic_heartbeat(self):
        while True:
            await asyncio.sleep(300)  # 5 minutes
            await self.send_event({
                'event_type': 'agent_heartbeat',
                'system_info': self.system_info,
                'raw_data': f"Windows agent {AGENT_ID} heartbeat"
            })

if __name__ == "__main__":
    agent = WindowsSOCAgent()
    asyncio.run(agent.start())
"@

$agentScript | Out-File -FilePath "$AgentDir\agent.py" -Encoding UTF8

# Install Python dependencies
Write-Host "📦 Installing Python dependencies..." -ForegroundColor Yellow
Set-Location $AgentDir
python -m pip install --upgrade pip
python -m pip install aiohttp psutil pywin32

# Create Windows service wrapper
Write-Host "🔧 Creating Windows service..." -ForegroundColor Yellow
$serviceWrapper = @"
import win32serviceutil
import win32service
import win32event
import servicemanager
import socket
import sys
import os
import subprocess

class SOCAgentService(win32serviceutil.ServiceFramework):
    _svc_name_ = "$ServiceName"
    _svc_display_name_ = "$ServiceDisplayName"
    _svc_description_ = "SOC Lite Security Monitoring Agent"

    def __init__(self, args):
        win32serviceutil.ServiceFramework.__init__(self, args)
        self.hWaitStop = win32event.CreateEvent(None, 0, 0, None)
        socket.setdefaulttimeout(60)

    def SvcStop(self):
        self.ReportServiceStatus(win32service.SERVICE_STOP_PENDING)
        win32event.SetEvent(self.hWaitStop)

    def SvcDoRun(self):
        servicemanager.LogMsg(servicemanager.EVENTLOG_INFORMATION_TYPE,
                              servicemanager.PYS_SERVICE_STARTED,
                              (self._svc_name_, ''))
        self.main()

    def main(self):
        # Run the agent
        agent_path = os.path.join(os.path.dirname(__file__), 'agent.py')
        subprocess.run([sys.executable, agent_path])

if __name__ == '__main__':
    win32serviceutil.HandleCommandLine(SOCAgentService)
"@

$serviceWrapper | Out-File -FilePath "$AgentDir\service.py" -Encoding UTF8

# Install the service
Write-Host "⚙️  Installing Windows service..." -ForegroundColor Yellow
python "$AgentDir\service.py" install

# Start the service
Write-Host "▶️  Starting SOC Agent service..." -ForegroundColor Yellow
python "$AgentDir\service.py" start

# Test connection
Write-Host "🔍 Testing connection to SOC server..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "$SOCServerURL/health" -UseBasicParsing -TimeoutSec 10
    if ($response.StatusCode -eq 200) {
        Write-Host "✅ Successfully connected to SOC server" -ForegroundColor Green
    }
} catch {
    Write-Host "⚠️  Warning: Could not connect to SOC server at $SOCServerURL" -ForegroundColor Yellow
    Write-Host "   Please check the server URL and network connectivity" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "🎉 SOC Lite Agent installation completed!" -ForegroundColor Green
Write-Host ""
Write-Host "📊 Monitor agent status:" -ForegroundColor Cyan
Write-Host "   Get-Service $ServiceName" -ForegroundColor White
Write-Host "   Get-EventLog -LogName Application -Source '$ServiceDisplayName'" -ForegroundColor White
Write-Host ""
Write-Host "📝 Log file: C:\soc-agent.log" -ForegroundColor Cyan
Write-Host "🔧 Agent directory: $AgentDir" -ForegroundColor Cyan
Write-Host ""
Write-Host "🛡️  Your Windows device is now protected by SOC Lite!" -ForegroundColor Green