# 🧪 Port Killer Extension Testing Guide

**Developer:** Aditya Singh  
**Repository:** https://github.com/Adii-5442/ulauncher-portKiller

## Quick Testing Steps

### 1. **Start ULauncher in Development Mode**
```bash
# Kill any running ULauncher instances
pkill ulauncher

# Start ULauncher in development mode
ulauncher --no-extensions --dev -v
```

### 2. **Test the Extension**
1. **Open ULauncher** (press `Ctrl+Space`)
2. **Type your keyword** (default: `port`)
3. **Check the results** - you should see active ports listed
4. **Try different queries**:
   - `port` - Show all active ports
   - `port 80` - Show only port 80
   - `port all` - Show system ports too
   - `port python` - Show Python processes

### 3. **Check Logs**
```bash
# Check extension logs
tail -f /tmp/port-killer-extension.log

# Check ULauncher logs
journalctl --user -u ulauncher --since "5 minutes ago"
```

## 🔍 Debugging Steps

### If Extension Doesn't Load

1. **Check File Permissions**:
   ```bash
   ls -la ~/.local/share/ulauncher/extensions/ulauncher-portKiller/
   ```

2. **Verify Dependencies**:
   ```bash
   python3 -c "import psutil; print('psutil OK')"
   ```

3. **Check Syntax**:
   ```bash
   python3 -m py_compile ~/.local/share/ulauncher/extensions/ulauncher-portKiller/main.py
   ```

4. **Test Extension Structure**:
   ```bash
   cd ~/.local/share/ulauncher/extensions/ulauncher-portKiller/
   ls -la
   ```

### If No Ports Show Up

1. **Check if ports are actually active**:
   ```bash
   netstat -tulpn | grep LISTEN
   ```

2. **Try system ports**:
   - Type `port all` in ULauncher
   - Or enable "Show System Ports" in settings

3. **Check permissions**:
   - Some ports might require elevated privileges

### If Extension Crashes

1. **Check logs**:
   ```bash
   tail -f /tmp/port-killer-extension.log
   ```

2. **Restart ULauncher**:
   ```bash
   pkill ulauncher
   ulauncher --no-extensions --dev -v
   ```

3. **Check Python version**:
   ```bash
   python3 --version
   ```

## 🛠️ Manual Testing

### Test Core Functionality
```bash
# Run the manual test script
cd /path/to/ulauncher-portKiller-main
python3 test_extension_manual.py
```

### Test Port Scanning
```bash
# Test port scanning directly
python3 -c "
import sys
sys.path.insert(0, '~/.local/share/ulauncher/extensions/ulauncher-portKiller')
from main import PortScanner
scanner = PortScanner()
ports = scanner.get_active_ports(False)
print(f'Found {len(ports)} ports')
for port in ports[:5]:
    print(f'Port {port.port} - {port.process_name}')
"
```

## 📋 Expected Behavior

### ✅ **Working Extension Should:**
- Show active ports when you type `port`
- Display port number, protocol, process name, and PID
- Allow filtering by port number, process name, or protocol
- Show system ports when you type `port all`
- Kill processes when you press Enter
- Show success/error messages after killing processes

### ❌ **Common Issues:**
- **No ports shown**: Try `port all` or check if processes are listening
- **Permission denied**: Some processes need elevated privileges
- **Extension not loading**: Check dependencies and file permissions
- **Empty results**: Verify active ports with `netstat -tulpn`

## 🔧 Troubleshooting Commands

```bash
# Check ULauncher status
systemctl --user status ulauncher

# View ULauncher logs
journalctl --user -u ulauncher -f

# Check extension directory
ls -la ~/.local/share/ulauncher/extensions/

# Test Python imports
python3 -c "import psutil, os, signal, subprocess, time, typing"

# Check port activity
ss -tulpn | grep LISTEN

# Test extension syntax
python3 -m py_compile ~/.local/share/ulauncher/extensions/ulauncher-portKiller/main.py
```

## 📞 Getting Help

If you encounter issues:

1. **Check the logs** first (`/tmp/port-killer-extension.log`)
2. **Verify all dependencies** are installed
3. **Test with simple queries** like `port` or `port all`
4. **Check ULauncher version** compatibility
5. **Review the troubleshooting section** above

---

**Happy Testing! 🚀**
