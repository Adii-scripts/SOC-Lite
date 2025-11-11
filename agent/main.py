#!/usr/bin/env python3
"""
SoC Lite Security Agent
Cross-platform security monitoring agent
"""

import asyncio
import logging
import signal
import sys
from datetime import datetime
from typing import List

from config import config
from monitors.auth_monitor import AuthMonitor
from monitors.network_monitor import NetworkMonitor
from monitors.process_monitor import ProcessMonitor
from communication.event_sender import EventSender
from communication.command_receiver import CommandReceiver
from utils.logger import setup_logging


class SecurityAgent:
    def __init__(self):
        self.running = False
        self.monitors = []
        self.event_sender = EventSender()
        self.command_receiver = CommandReceiver()
        self.tasks = []
        
        # Initialize monitors
        self.auth_monitor = AuthMonitor(self.event_sender)
        self.network_monitor = NetworkMonitor(self.event_sender)
        self.process_monitor = ProcessMonitor(self.event_sender)
        
        self.monitors = [
            self.auth_monitor,
            self.network_monitor,
            self.process_monitor
        ]

    async def start(self):
        """Start the security agent"""
        logging.info("Starting SoC Lite Security Agent")
        self.running = True
        
        try:
            # Start event sender
            await self.event_sender.start()
            
            # Start command receiver
            await self.command_receiver.start()
            
            # Start all monitors
            for monitor in self.monitors:
                task = asyncio.create_task(monitor.start())
                self.tasks.append(task)
                logging.info(f"Started {monitor.__class__.__name__}")
            
            # Keep running
            while self.running:
                await asyncio.sleep(1)
                
        except Exception as e:
            logging.error(f"Error in agent main loop: {e}")
        finally:
            await self.stop()

    async def stop(self):
        """Stop the security agent"""
        logging.info("Stopping SoC Lite Security Agent")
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
        
        logging.info("Agent stopped")

    def signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        logging.info(f"Received signal {signum}, shutting down...")
        self.running = False


async def main():
    """Main entry point"""
    setup_logging()
    
    agent = SecurityAgent()
    
    # Setup signal handlers
    signal.signal(signal.SIGINT, agent.signal_handler)
    signal.signal(signal.SIGTERM, agent.signal_handler)
    
    try:
        await agent.start()
    except KeyboardInterrupt:
        logging.info("Received keyboard interrupt")
    except Exception as e:
        logging.error(f"Unexpected error: {e}")
    finally:
        await agent.stop()


if __name__ == "__main__":
    if sys.platform == "win32":
        # Windows specific event loop policy
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    
    asyncio.run(main())