import os
from dataclasses import dataclass
from typing import List, Dict, Optional
import yaml


@dataclass
class ProductionConfig:
    # Backend connection
    backend_url: str = "http://localhost:8000"
    websocket_url: str = "ws://localhost:8000/ws"
    
    # Agent configuration
    agent_mode: str = "production"
    agent_id: str = "prod-agent-001"
    
    # Monitoring capabilities
    network_monitoring: bool = True
    log_monitoring: bool = True
    process_monitoring: bool = True
    file_monitoring: bool = True
    threat_intel_enabled: bool = True
    
    # Network monitoring settings
    network_interfaces: List[str] = None
    packet_capture: bool = True
    deep_packet_inspection: bool = True
    network_anomaly_detection: bool = True
    
    # Detection thresholds (production tuned)
    failed_login_threshold: int = 5      # More sensitive
    port_scan_threshold: int = 15        # More ports to reduce false positives
    ping_flood_threshold: int = 200      # Higher threshold for production
    connection_rate_limit: int = 1000    # Connections per minute
    
    # Log monitoring
    log_paths: List[str] = None
    log_formats: Dict[str, str] = None
    
    # Process monitoring
    suspicious_processes: List[str] = None
    process_whitelist: List[str] = None
    
    # File monitoring
    monitored_directories: List[str] = None
    file_integrity_check: bool = True
    
    # Threat intelligence
    threat_feeds: List[str] = None
    threat_intel_update_interval: int = 3600  # 1 hour
    
    # Performance settings
    max_events_per_second: int = 1000
    event_batch_size: int = 100
    memory_limit_mb: int = 512
    
    # Security settings
    encryption_enabled: bool = True
    api_key: Optional[str] = None
    
    # Logging
    log_level: str = "INFO"
    log_file: str = "/app/logs/agent.log"
    max_log_size_mb: int = 100
    
    def __post_init__(self):
        # Load from environment variables
        self.backend_url = os.getenv("SOC_BACKEND_URL", self.backend_url)
        self.websocket_url = os.getenv("SOC_WEBSOCKET_URL", self.websocket_url)
        self.agent_mode = os.getenv("AGENT_MODE", self.agent_mode)
        self.agent_id = os.getenv("AGENT_ID", self.agent_id)
        
        # Monitoring toggles
        self.network_monitoring = os.getenv("NETWORK_MONITORING", "true").lower() == "true"
        self.log_monitoring = os.getenv("LOG_MONITORING", "true").lower() == "true"
        self.process_monitoring = os.getenv("PROCESS_MONITORING", "true").lower() == "true"
        self.file_monitoring = os.getenv("FILE_MONITORING", "true").lower() == "true"
        self.threat_intel_enabled = os.getenv("THREAT_INTEL_ENABLED", "true").lower() == "true"
        
        # Load configuration file if exists
        config_file = os.getenv("AGENT_CONFIG_FILE", "/app/config/agent.yml")
        if os.path.exists(config_file):
            self._load_config_file(config_file)
        
        # Set default values
        self._set_defaults()
    
    def _load_config_file(self, config_file: str):
        """Load configuration from YAML file"""
        try:
            with open(config_file, 'r') as f:
                config_data = yaml.safe_load(f)
            
            # Update configuration with file values
            for key, value in config_data.items():
                if hasattr(self, key):
                    setattr(self, key, value)
                    
        except Exception as e:
            print(f"Warning: Could not load config file {config_file}: {e}")
    
    def _set_defaults(self):
        """Set default values for lists and dictionaries"""
        if self.network_interfaces is None:
            self.network_interfaces = self._get_default_interfaces()
        
        if self.log_paths is None:
            self.log_paths = self._get_default_log_paths()
        
        if self.log_formats is None:
            self.log_formats = {
                "/var/log/auth.log": "syslog",
                "/var/log/secure": "syslog",
                "/var/log/messages": "syslog",
                "/var/log/syslog": "syslog"
            }
        
        if self.suspicious_processes is None:
            self.suspicious_processes = [
                "mimikatz", "psexec", "procdump", "pwdump",
                "fgdump", "gsecdump", "wce", "lsadump",
                "nc", "ncat", "netcat", "socat"
            ]
        
        if self.process_whitelist is None:
            self.process_whitelist = [
                "systemd", "kernel", "init", "ssh", "sshd",
                "docker", "containerd", "python", "node"
            ]
        
        if self.monitored_directories is None:
            self.monitored_directories = [
                "/etc", "/bin", "/sbin", "/usr/bin", "/usr/sbin",
                "/home", "/root", "/tmp", "/var/tmp"
            ]
        
        if self.threat_feeds is None:
            self.threat_feeds = [
                "https://feodotracker.abuse.ch/downloads/ipblocklist.txt",
                "https://www.spamhaus.org/drop/drop.txt",
                "https://rules.emergingthreats.net/open/suricata/rules/"
            ]
    
    def _get_default_interfaces(self) -> List[str]:
        """Get default network interfaces to monitor"""
        try:
            import netifaces
            interfaces = []
            for interface in netifaces.interfaces():
                if interface != 'lo':  # Skip loopback
                    interfaces.append(interface)
            return interfaces[:3]  # Monitor up to 3 interfaces
        except ImportError:
            return ["eth0", "ens33", "enp0s3"]  # Common interface names
    
    def _get_default_log_paths(self) -> List[str]:
        """Get default log paths based on OS"""
        import platform
        
        if platform.system() == "Windows":
            return [
                "C:\\Windows\\System32\\winevt\\Logs\\Security.evtx",
                "C:\\Windows\\System32\\winevt\\Logs\\System.evtx"
            ]
        else:
            return [
                "/var/log/auth.log",
                "/var/log/secure",
                "/var/log/messages",
                "/var/log/syslog"
            ]
    
    def to_dict(self) -> Dict:
        """Convert configuration to dictionary"""
        return {
            key: getattr(self, key)
            for key in dir(self)
            if not key.startswith('_') and not callable(getattr(self, key))
        }
    
    def validate(self) -> bool:
        """Validate configuration"""
        required_fields = ['backend_url', 'websocket_url', 'agent_id']
        
        for field in required_fields:
            if not getattr(self, field):
                raise ValueError(f"Required configuration field '{field}' is missing")
        
        # Validate thresholds
        if self.failed_login_threshold < 1:
            raise ValueError("failed_login_threshold must be >= 1")
        
        if self.port_scan_threshold < 5:
            raise ValueError("port_scan_threshold must be >= 5")
        
        return True