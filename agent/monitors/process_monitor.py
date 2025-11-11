import asyncio
import psutil
import platform
from datetime import datetime
from typing import Set, List
from monitors.base_monitor import BaseMonitor
from config import config


class ProcessMonitor(BaseMonitor):
    """Process monitoring for suspicious activity"""
    
    def __init__(self, event_sender):
        super().__init__(event_sender, "process")
        self.monitored_processes: Set[int] = set()
        self.suspicious_patterns = [
            # PowerShell suspicious flags
            "-enc", "-encodedcommand", "-nop", "-noprofile",
            "-w hidden", "-windowstyle hidden", "-ep bypass",
            "-executionpolicy bypass",
            
            # CMD suspicious patterns
            "cmd.exe /c", "cmd /c", "powershell.exe -",
            
            # Common attack tools
            "mimikatz", "psexec", "wmic", "certutil",
            "bitsadmin", "regsvr32", "rundll32",
            
            # Suspicious network commands
            "netsh", "netstat", "nslookup", "ping -t",
            "telnet", "nc ", "ncat", "netcat"
        ]
        
    async def monitor_loop(self):
        """Main process monitoring loop"""
        while self.running:
            try:
                await self._monitor_new_processes()
                await self._monitor_running_processes()
                
                await asyncio.sleep(config.process_check_interval)
                
            except Exception as e:
                self.logger.error(f"Error in process monitoring: {e}")
                await asyncio.sleep(30)
    
    async def _monitor_new_processes(self):
        """Monitor for new suspicious processes"""
        try:
            current_pids = set()
            
            for proc in psutil.process_iter(['pid', 'name', 'cmdline', 'create_time']):
                try:
                    pid = proc.info['pid']
                    current_pids.add(pid)
                    
                    # Check if this is a new process
                    if pid not in self.monitored_processes:
                        await self._analyze_process(proc.info)
                        
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            # Update monitored processes
            self.monitored_processes = current_pids
            
        except Exception as e:
            self.logger.error(f"Error monitoring new processes: {e}")
    
    async def _monitor_running_processes(self):
        """Monitor running processes for suspicious behavior"""
        try:
            for proc in psutil.process_iter(['pid', 'name', 'cmdline', 'connections']):
                try:
                    # Check for processes with many network connections
                    if proc.info['connections'] and len(proc.info['connections']) > 50:
                        await self.send_event(
                            "suspicious_process",
                            source_ip=self.get_local_ip(),
                            process_name=proc.info['name'],
                            command_line=' '.join(proc.info['cmdline']) if proc.info['cmdline'] else '',
                            connection_count=len(proc.info['connections'])
                        )
                        
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
                    
        except Exception as e:
            self.logger.error(f"Error monitoring running processes: {e}")
    
    async def _analyze_process(self, proc_info: dict):
        """Analyze a process for suspicious activity"""
        try:
            name = proc_info.get('name', '').lower()
            cmdline = proc_info.get('cmdline', [])
            cmdline_str = ' '.join(cmdline).lower() if cmdline else ''
            
            # Check for PowerShell/CMD execution
            if name in ['powershell.exe', 'cmd.exe', 'bash', 'sh']:
                await self.send_event(
                    "process_execution",
                    source_ip=self.get_local_ip(),
                    process_name=name,
                    command_line=cmdline_str
                )
                
                # Check for suspicious flags
                if self._is_suspicious_command(cmdline_str):
                    await self.send_event(
                        "suspicious_process",
                        source_ip=self.get_local_ip(),
                        process_name=name,
                        command_line=cmdline_str
                    )
            
            # Check for suspicious process names
            elif self._is_suspicious_process_name(name):
                await self.send_event(
                    "suspicious_process",
                    source_ip=self.get_local_ip(),
                    process_name=name,
                    command_line=cmdline_str
                )
            
            # Check for processes running from temp directories
            elif self._is_temp_directory_execution(cmdline_str):
                await self.send_event(
                    "suspicious_process",
                    source_ip=self.get_local_ip(),
                    process_name=name,
                    command_line=cmdline_str
                )
                
        except Exception as e:
            self.logger.error(f"Error analyzing process: {e}")
    
    def _is_suspicious_command(self, cmdline: str) -> bool:
        """Check if command line contains suspicious patterns"""
        return any(pattern in cmdline for pattern in self.suspicious_patterns)
    
    def _is_suspicious_process_name(self, name: str) -> bool:
        """Check if process name is suspicious"""
        suspicious_names = [
            'mimikatz', 'psexec', 'procdump', 'pwdump',
            'fgdump', 'gsecdump', 'wce', 'lsadump'
        ]
        return any(sus_name in name for sus_name in suspicious_names)
    
    def _is_temp_directory_execution(self, cmdline: str) -> bool:
        """Check if process is running from temp directory"""
        temp_paths = [
            '/tmp/', '/var/tmp/', 'c:\\temp\\', 'c:\\windows\\temp\\',
            '%temp%', '$temp', '/dev/shm/'
        ]
        return any(temp_path in cmdline for temp_path in temp_paths)