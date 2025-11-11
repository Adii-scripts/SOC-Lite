#!/usr/bin/env python3
"""
SoC Lite Production Security Agent
Real-time security monitoring with live threat detection
"""

import asyncio
import logging
import signal
import sys
import os
from datetime import datetime
from typing import List

from config_production import ProductionConfig
from monitors.network_monitor_prod import ProductionNetworkMonitor
from monitors.auth_monitor_prod import ProductionAuthMonitor
from monitors.process_monitor_prod import ProductionProcessMonitor
from monitors.file_monitor_prod import ProductionFileMonitor
from monitors.threat_intel_monitor import ThreatIntelMonitor
from communication.event_sender_prod import ProductionEventSender
from communication.command_receiver_prod import ProductionCommandReceiver
from utils.logger_prod import setup_production_logging
from utils.metrics import MetricsCollector


class ProductionSecurityAgent:
    def __init__(self):
        self.config = ProductionConfig()
        self.running = False
        self.monitors = []
        self.event_sender = ProductionEventSender()
        self.command_receiver = ProductionCommandReceiver()
        self.metrics = MetricsCollector()
        self.tasks = []
        
        # Initialize production monitors
        self.network_monitor = ProductionNetworkMonitor(self.event_sender, self.metrics)
        self.auth_monitor = ProductionAuthMonitor(self.event_sender, self.metrics)
        self.process_monitor = ProductionProcessMonitor(self.event_sender, self.metrics)
        self.file_monitor = ProductionFileMonitor(self.event_sender, self.metrics)
        self.threat_intel_monitor = ThreatIntelMonitor(self.event_sender, self.metrics)
        
        self.monitors = [
            self.network_monitor,
            self.auth_monitor,
            self.process_monitor,
            self.file_monitor,
            self.threat_intel_monitor
        ]

    async def start(self):
        """Start the production security agent"""
        logging.info("🚀 Starting SoC Lite Production Security Agent")
        logging.info(f"📊 Agent Mode: {self.config.agent_mode}")
        logging.info(f"🔍 Network Monitoring: {self.config.network_monitoring}")
        logging.info(f"📋 Log Monitoring: {self.config.log_monitoring}")
        logging.info(f"⚙️ Process Monitoring: {self.config.process_monitoring}")
        
        self.running = True
        
        try:
            # Start metrics collection
            await self.metrics.start()
            
            # Start event sender
            await self.event_sender.start()
            
            # Start command receiver
            await self.command_receiver.start()
            
            # Start all monitors based on configuration
            for monitor in self.monitors:
                if self._should_start_monitor(monitor):
                    task = asyncio.create_task(monitor.start())
                    self.tasks.append(task)
                    logging.info(f"✅ Started {monitor.__class__.__name__}")
            
            # Start health check endpoint
            health_task = asyncio.create_task(self._health_check_server())
            self.tasks.append(health_task)
            
            # Keep running
            while self.running:
                await asyncio.sleep(1)
                
                # Check monitor health
                await self._check_monitor_health()
                
        except Exception as e:
            logging.error(f"❌ Error in agent main loop: {e}")
        finally:
            await self.stop()

    def _should_start_monitor(self, monitor) -> bool:
        """Determine if a monitor should be started based on configuration"""
        monitor_name = monitor.__class__.__name__.lower()
        
        if 'network' in monitor_name:
            return self.config.network_monitoring
        elif 'auth' in monitor_name:
            return self.config.log_monitoring
        elif 'process' in monitor_name:
            return self.config.process_monitoring
        elif 'file' in monitor_name:
            return self.config.file_monitoring
        elif 'threat' in monitor_name:
            return self.config.threat_intel_enabled
        
        return True

    async def _check_monitor_health(self):
        """Check health of all monitors"""
        for monitor in self.monitors:
            if hasattr(monitor, 'is_healthy'):
                if not await monitor.is_healthy():
                    logging.warning(f"⚠️ Monitor {monitor.__class__.__name__} is unhealthy")
                    # Restart monitor if needed
                    await self._restart_monitor(monitor)

    async def _restart_monitor(self, monitor):
        """Restart a failed monitor"""
        try:
            logging.info(f"🔄 Restarting {monitor.__class__.__name__}")
            await monitor.stop()
            await asyncio.sleep(5)
            task = asyncio.create_task(monitor.start())
            self.tasks.append(task)
        except Exception as e:
            logging.error(f"❌ Failed to restart monitor: {e}")

    async def _health_check_server(self):
        """Simple health check HTTP server"""
        from aiohttp import web
        
        async def health_handler(request):
            health_status = {
                "status": "healthy" if self.running else "unhealthy",
                "timestamp": datetime.utcnow().isoformat(),
                "monitors": {
                    monitor.__class__.__name__: getattr(monitor, 'is_running', True)
                    for monitor in self.monitors
                },
                "metrics": await self.metrics.get_summary()
            }
            return web.json_response(health_status)
        
        app = web.Application()
        app.router.add_get('/health', health_handler)
        app.router.add_get('/metrics', self._metrics_handler)
        
        runner = web.AppRunner(app)
        await runner.setup()
        site = web.TCPSite(runner, '0.0.0.0', 8001)
        await site.start()
        
        logging.info("🏥 Health check server started on port 8001")
        
        # Keep server running
        while self.running:
            await asyncio.sleep(1)

    async def _metrics_handler(self, request):
        """Prometheus metrics endpoint"""
        metrics_data = await self.metrics.get_prometheus_metrics()
        return web.Response(text=metrics_data, content_type='text/plain')

    async def stop(self):
        """Stop the production security agent"""
        logging.info("🛑 Stopping SoC Lite Production Security Agent")
        self.running = False
        
        # Cancel all tasks
        for task in self.tasks:
            task.cancel()
        
        # Stop monitors
        for monitor in self.monitors:
            await monitor.stop()
        
        # Stop communication
        await self.event_sender.stop()
        await self.command_receiver.stop()
        
        # Stop metrics
        await self.metrics.stop()
        
        logging.info("✅ Production agent stopped")

    def signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        logging.info(f"📡 Received signal {signum}, shutting down...")
        self.running = False


async def main():
    """Main entry point for production agent"""
    setup_production_logging()
    
    # Check if running with required privileges
    if os.geteuid() != 0:
        logging.warning("⚠️ Agent not running as root - some monitoring features may be limited")
    
    agent = ProductionSecurityAgent()
    
    # Setup signal handlers
    signal.signal(signal.SIGINT, agent.signal_handler)
    signal.signal(signal.SIGTERM, agent.signal_handler)
    
    try:
        await agent.start()
    except KeyboardInterrupt:
        logging.info("⌨️ Received keyboard interrupt")
    except Exception as e:
        logging.error(f"💥 Unexpected error: {e}")
    finally:
        await agent.stop()


if __name__ == "__main__":
    if sys.platform == "win32":
        # Windows specific event loop policy
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    
    asyncio.run(main())