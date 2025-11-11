import os
from dataclasses import dataclass
from typing import Optional


@dataclass
class AgentConfig:
    # Backend connection
    backend_url: str = "http://localhost:8000"
    websocket_url: str = "ws://localhost:8000/ws"
    
    # Monitoring intervals (seconds)
    auth_check_interval: int = 30
    network_check_interval: int = 10
    process_check_interval: int = 15
    
    # Detection thresholds
    failed_login_threshold: int = 3  # per minute
    port_scan_threshold: int = 10    # unique ports in 30s
    ping_flood_threshold: int = 100  # packets per second
    
    # System paths
    auth_log_path: Optional[str] = None
    
    # Agent settings
    agent_id: str = "agent-001"
    debug: bool = False
    
    def __post_init__(self):
        # Load from environment
        self.backend_url = os.getenv("SOC_BACKEND_URL", self.backend_url)
        self.websocket_url = os.getenv("SOC_WEBSOCKET_URL", self.websocket_url)
        self.debug = os.getenv("SOC_DEBUG", "false").lower() == "true"
        
        # Set OS-specific paths
        import platform
        if platform.system() == "Windows":
            self.auth_log_path = "C:\\Windows\\System32\\winevt\\Logs\\Security.evtx"
        else:
            self.auth_log_path = "/var/log/auth.log"


# Global config instance
config = AgentConfig()