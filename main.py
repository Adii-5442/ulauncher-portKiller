import os
import signal
import logging
import psutil
import subprocess
from time import time
from typing import List, Optional, Tuple

from ulauncher.api.client.Extension import Extension
from ulauncher.api.client.EventListener import EventListener
from ulauncher.api.shared.event import KeywordQueryEvent, ItemEnterEvent
from ulauncher.api.shared.item.ExtensionResultItem import ExtensionResultItem
from ulauncher.api.shared.action.RenderResultListAction import RenderResultListAction
from ulauncher.api.shared.action.ExtensionCustomAction import ExtensionCustomAction
from ulauncher.api.shared.action.HideWindowAction import HideWindowAction
from ulauncher.api.shared.action.CopyToClipboardAction import CopyToClipboardAction

# Enhanced logging setup
logger = logging.getLogger(__name__)
if not logger.handlers:
    # Create a more comprehensive logging setup
    logging.basicConfig(
        level=logging.DEBUG,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('/tmp/port-killer-extension.log', mode='a')
        ]
    )
    logger.info("Port Killer Extension logging initialized")


class PortInfo:
    """Data structure for port information"""
    def __init__(self, port: int, protocol: str, pid: int, process_name: str, 
                 local_address: str, remote_address: str = ""):
        self.port = port
        self.protocol = protocol
        self.pid = pid
        self.process_name = process_name
        self.local_address = local_address
        self.remote_address = remote_address

    def __repr__(self):
        return f"PortInfo(port={self.port}, protocol={self.protocol}, pid={self.pid}, process={self.process_name})"


class PortScanner:
    """Handles port discovery and process management"""
    
    def __init__(self):
        self._cache = {}
        self._cache_time = 0
        self._cache_duration = 2  # Cache for 2 seconds
    
    def get_active_ports(self, show_system_ports: bool = False) -> List[PortInfo]:
        """Get list of active ports with process information"""
        logger.info(f"get_active_ports called with show_system_ports={show_system_ports}")
        current_time = time()
        
        # Use cache if available and fresh
        if (current_time - self._cache_time < self._cache_duration and 
            show_system_ports in self._cache):
            logger.info("Returning cached port data")
            return self._cache[show_system_ports]
        
        ports = []
        logger.info("Starting fresh port scan...")
        
        try:
            # Get network connections using psutil
            logger.info("Calling psutil.net_connections()...")
            connections = psutil.net_connections(kind='inet')
            logger.info(f"psutil returned {len(connections)} connections")
            
            for conn in connections:
                if conn.status == psutil.CONN_LISTEN and conn.laddr:
                    port = conn.laddr.port
                    
                    # Filter system ports if requested
                    if not show_system_ports and port < 1024:
                        continue
                    
                    try:
                        # Get process information
                        if conn.pid:
                            process = psutil.Process(conn.pid)
                            process_name = process.name()
                            
                            # Determine protocol
                            protocol = "TCP" if conn.type == 1 else "UDP"
                            
                            # Format addresses
                            local_addr = f"{conn.laddr.ip}:{conn.laddr.port}"
                            remote_addr = ""
                            if conn.raddr:
                                remote_addr = f"{conn.raddr.ip}:{conn.raddr.port}"
                            
                            port_info = PortInfo(
                                port=port,
                                protocol=protocol,
                                pid=conn.pid,
                                process_name=process_name,
                                local_address=local_addr,
                                remote_address=remote_addr
                            )
                            ports.append(port_info)
                            
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        # Process may have died or we don't have permission
                        continue
                        
        except Exception as e:
            logger.error(f"Error scanning ports: {e}")
            # Fallback to system commands if psutil fails
            ports = self._fallback_port_scan(show_system_ports)
        
        # Cache the results
        self._cache[show_system_ports] = ports
        self._cache_time = current_time
        
        return ports
    
    def _fallback_port_scan(self, show_system_ports: bool) -> List[PortInfo]:
        """Fallback method using system commands"""
        ports = []
        
        try:
            # Try netstat first
            cmd = ["netstat", "-tulpn"]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
            
            if result.returncode == 0:
                lines = result.stdout.split('\n')
                for line in lines[2:]:  # Skip header lines
                    if 'LISTEN' in line:
                        parts = line.split()
                        if len(parts) >= 7:
                            try:
                                # Parse netstat output
                                proto = parts[0].upper()
                                local_addr = parts[3]
                                if ':' in local_addr:
                                    port = int(local_addr.split(':')[-1])
                                    
                                    if not show_system_ports and port < 1024:
                                        continue
                                    
                                    # Extract PID and process name
                                    pid_process = parts[6] if len(parts) > 6 else "0/-"
                                    if '/' in pid_process:
                                        pid_str, process_name = pid_process.split('/', 1)
                                        try:
                                            pid = int(pid_str)
                                        except ValueError:
                                            pid = 0
                                    else:
                                        pid = 0
                                        process_name = "unknown"
                                    
                                    port_info = PortInfo(
                                        port=port,
                                        protocol=proto,
                                        pid=pid,
                                        process_name=process_name,
                                        local_address=local_addr,
                                        remote_address=""
                                    )
                                    ports.append(port_info)
                                    
                            except (ValueError, IndexError):
                                continue
                                
        except (subprocess.TimeoutExpired, subprocess.SubprocessError, FileNotFoundError):
            logger.warning("Fallback port scanning failed")
        
        return ports
    
    def kill_process(self, pid: int, kill_method: str = "SIGTERM") -> Tuple[bool, str]:
        """Kill a process by PID"""
        try:
            if pid <= 0:
                return False, "Invalid process ID"
            
            # Check if process exists
            if not psutil.pid_exists(pid):
                return False, f"Process {pid} not found"
            
            process = psutil.Process(pid)
            process_name = process.name()
            
            # Determine signal to use
            sig = signal.SIGTERM if kill_method == "SIGTERM" else signal.SIGKILL
            
            # Kill the process
            os.kill(pid, sig)
            
            return True, f"Successfully killed {process_name} (PID: {pid})"
            
        except psutil.NoSuchProcess:
            return False, f"Process {pid} not found"
        except psutil.AccessDenied:
            return False, f"Permission denied to kill process {pid}"
        except ProcessLookupError:
            return False, f"Process {pid} not found"
        except PermissionError:
            return False, f"Permission denied to kill process {pid}"
        except Exception as e:
            return False, f"Error killing process {pid}: {str(e)}"


class PortQueryEventListener(EventListener):
    """Handles keyword queries for port listing"""
    
    def __init__(self):
        logger.info("Initializing PortQueryEventListener")
        self.scanner = PortScanner()
        logger.info("PortQueryEventListener initialized successfully")
    
    def on_event(self, event, extension):
        logger.info(f"PortQueryEventListener received event: {type(event).__name__}")
        query = event.get_argument() or ""
        logger.info(f"Query argument: '{query}'")
        
        try:
            # Get preferences
            show_system_ports = extension.preferences.get('show_system_ports') == 'true'
            logger.info(f"Show system ports setting: {show_system_ports}")
            
            # Check if user wants to see all ports (including system ports)
            if query and query.lower() in ['all', 'system', 'sys']:
                show_system_ports = True
                logger.info("User requested system ports, enabling show_system_ports")
            
            # Get active ports
            logger.info("Starting port scan...")
            ports = self.scanner.get_active_ports(show_system_ports)
            logger.info(f"Port scan completed, found {len(ports)} ports")
            
            # Filter ports based on query
            if query and query.lower() not in ['all', 'system', 'sys']:
                filtered_ports = []
                query_lower = query.lower()
                
                for port in ports:
                    # Check if query matches port number, process name, or protocol
                    if (str(port.port) in query or 
                        query_lower in port.process_name.lower() or
                        query_lower in port.protocol.lower()):
                        filtered_ports.append(port)
                
                ports = filtered_ports
            
            # Limit results for performance
            ports = ports[:15]
            
            # Create result items
            items = []
            
            if not ports:
                items.append(ExtensionResultItem(
                    icon='images/icon.svg',
                    name='🔍 No active ports found',
                    description='No processes using network ports match your query • Try "port all" to see system ports',
                    on_enter=HideWindowAction()
                ))
                
                # Add help item
                items.append(ExtensionResultItem(
                    icon='images/icon.svg',
                    name='💡 Usage Tips',
                    description='Type port number, process name, or "all" to show system ports • Alt+Enter copies port number',
                    on_enter=HideWindowAction()
                ))
            else:
                # Add header item with instructions
                items.append(ExtensionResultItem(
                    icon='images/icon.svg',
                    name='⚡ Port Killer - Select a port to terminate',
                    description=f'Found {len(ports)} active port(s) • Press Enter to kill process',
                    on_enter=HideWindowAction()
                ))
                
                for port in ports:
                    # Create modern, informative display
                    protocol_icon = "🔗" if port.protocol == "TCP" else "📡"
                    status_icon = "🟢" if port.pid > 0 else "🔴"
                    
                    name = f"{protocol_icon} Port {port.port} ({port.protocol}) - {port.process_name}"
                    description = f"{status_icon} PID: {port.pid} • {port.local_address} • Click to terminate"
                    
                    # Add copy port number action as secondary action
                    items.append(ExtensionResultItem(
                        icon='images/icon.svg',
                        name=name,
                        description=description,
                        on_enter=ExtensionCustomAction({
                            'action': 'kill_process',
                            'pid': port.pid,
                            'port': port.port,
                            'process_name': port.process_name
                        }),
                        on_alt_enter=CopyToClipboardAction(str(port.port))
                    ))
            
            return RenderResultListAction(items)
            
        except Exception as e:
            logger.error(f"Error in port query: {e}")
            return RenderResultListAction([
                ExtensionResultItem(
                    icon='images/icon.svg',
                    name='⚠️ Error scanning ports',
                    description=f'Failed to scan ports: {str(e)} • Check permissions or try again',
                    on_enter=HideWindowAction()
                )
            ])


class PortKillEventListener(EventListener):
    """Handles process termination when user selects a port"""
    
    def __init__(self):
        self.scanner = PortScanner()
    
    def on_event(self, event, extension):
        try:
            data = event.get_data() or {}
            logger.info(f"PortKillEventListener received: {data}")

            action = data.get('action')
            
            if action == 'kill_process':
                pid = data.get('pid')
                port = data.get('port')
                process_name = data.get('process_name', 'unknown')
                kill_method = extension.preferences.get('kill_method', 'SIGTERM')
                
                logger.info(f"Killing process {process_name} (PID: {pid}) on port {port}")
                success, message = self.scanner.kill_process(pid, kill_method)
                
                if success:
                    result_item = ExtensionResultItem(
                        icon='images/icon.svg',
                        name=f'✅ Successfully killed {process_name}',
                        description=f'Process terminated on port {port} • PID: {pid}',
                        on_enter=HideWindowAction()
                    )
                else:
                    result_item = ExtensionResultItem(
                        icon='images/icon.svg',
                        name=f'❌ Failed to kill {process_name}',
                        description=f'Error: {message} • Port: {port}',
                        on_enter=HideWindowAction()
                    )
                return RenderResultListAction([result_item])

            # Unknown action or no action - just hide
            logger.warning(f"No valid action found in data: {data}")
            return HideWindowAction()
            
        except Exception as e:
            logger.error(f"Error in PortKillEventListener: {e}")
            return RenderResultListAction([
                ExtensionResultItem(
                    icon='images/icon.svg',
                    name='⚠️ Error occurred',
                    description=f'Unexpected error: {str(e)} • Please try again',
                    on_enter=HideWindowAction()
                )
            ])


class PortKillerExtension(Extension):
    """Main extension class"""
    
    def __init__(self):
        logger.info("Initializing PortKillerExtension")
        try:
            super().__init__()
            logger.info("Extension base class initialized successfully")
            
            # Subscribe to events
            self.subscribe(KeywordQueryEvent, PortQueryEventListener())
            self.subscribe(ItemEnterEvent, PortKillEventListener())
            logger.info("Event listeners subscribed successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize PortKillerExtension: {e}")
            raise


if __name__ == '__main__':
    logger.info("Starting Port Killer Extension")
    try:
        extension = PortKillerExtension()
        logger.info("Extension created successfully, starting run loop")
        extension.run()
    except Exception as e:
        logger.error(f"Fatal error in main execution: {e}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        raise
