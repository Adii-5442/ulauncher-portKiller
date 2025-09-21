<div align="center">

# 🔌 Port Killer for ULauncher

<img src="images/icon.png" alt="Port Killer Icon" width="128" height="128">

**A modern ULauncher extension for terminating processes by port number**

[![ULauncher v5](https://img.shields.io/badge/ULauncher-v5-blue.svg)](https://ulauncher.io/)
[![Python 3.6+](https://img.shields.io/badge/Python-3.6+-green.svg)](https://python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

*Kill processes instantly with a beautiful, modern interface*

</div>

## ✨ Features

<table>
<tr>
<td width="50%">

### 🎯 **Core Functionality**
- 🔍 **Smart Port Discovery** - Scan all active network ports
- ⚡ **Instant Process Termination** - Kill processes with one click
- 📊 **Rich Process Information** - Port, protocol, PID, and process name
- 🔄 **Real-time Updates** - Live port scanning with smart caching

</td>
<td width="50%">

### 🎨 **Modern UI**
- 🌟 **Beautiful Interface** - Modern design with emojis and icons
- 🔍 **Smart Search** - Filter by port, process name, or protocol
- 📋 **Copy Functionality** - Alt+Enter to copy port numbers
- ⚙️ **Highly Configurable** - Customize keywords and behavior

</td>
</tr>
</table>

## 🚀 Installation

### Method 1: ULauncher GUI (Recommended)

1. **Open ULauncher** and go to Extensions (or press `Ctrl+,`)
2. **Click "Add extension"** and paste this repository URL:
   ```
   https://github.com/Adii-5442/ulauncher-portKiller
   ```
3. **Install dependencies** (required):
   ```bash
   pip install psutil
   ```
4. **Configure** the extension preferences and start using it!

### Method 2: Manual Installation

```bash
# Navigate to ULauncher extensions directory
cd ~/.local/share/ulauncher/extensions

# Clone the repository
git clone https://github.com/Adii-5442/ulauncher-portKiller.git

# Install dependencies
pip install psutil

# Restart ULauncher
```

### 📋 Requirements

- **ULauncher v5+** with Extension API v2
- **Python 3.6+**
- **psutil** library
- **Linux/macOS** (Windows support limited)

## 🎮 Usage

### Quick Start

1. **Open ULauncher** (default: `Ctrl+Space`)
2. **Type your keyword** (default: `port`)
3. **Browse active ports** with rich process information
4. **Press Enter** to terminate a process instantly
5. **Get instant feedback** on success/failure

### 🔍 Search Examples

<table>
<tr>
<td width="50%">

**Basic Queries:**
- `port` - Show all active ports
- `port 80` - Show only port 80
- `port 3000` - Show port 3000

**Process Search:**
- `port nginx` - Show nginx processes
- `port python` - Show Python processes
- `port node` - Show Node.js processes

</td>
<td width="50%">

**Protocol Filtering:**
- `port tcp` - Show only TCP ports
- `port udp` - Show only UDP ports

**System Ports:**
- `port all` - Show all ports (including system)
- `port system` - Show system ports
- `port sys` - Show system ports

**Advanced:**
- `port 8080 tcp` - Show TCP port 8080
- `port :3000` - Show port 3000

</td>
</tr>
</table>

### ⌨️ Keyboard Shortcuts

- **Enter** - Kill the selected process
- **Alt+Enter** - Copy port number to clipboard
- **Escape** - Close ULauncher
- **Arrow Keys** - Navigate through results

## ⚙️ Configuration

Access extension preferences through **ULauncher Settings** → **Extensions** → **Port Killer**

<table>
<tr>
<td width="33%">

### 🔑 **Keyword**
- **Default**: `port`
- **Description**: The keyword to trigger the port killer
- **Examples**: 
  - `kill` - Shorter command
  - `pk` - Very short
  - `terminate` - More descriptive

</td>
<td width="33%">

### 🔒 **Show System Ports**
- **Default**: No
- **Options**: Yes / No
- **Description**: Include system/privileged ports (< 1024)
- **Note**: Use `port all` to temporarily show system ports

</td>
<td width="33%">

### ⚡ **Kill Method**
- **Default**: Graceful (SIGTERM)
- **Options**:
  - **Graceful** - Allows cleanup
  - **Force** - Immediate termination
- **Description**: Process termination method

</td>
</tr>
</table>

## 🔧 Technical Details

### 📦 Dependencies
- **psutil** - Cross-platform system and process monitoring
- **Python 3.6+** - Required for ULauncher extensions
- **ULauncher v5+** - Extension API v2 support

### 🔍 Port Detection Methods
1. **Primary**: `psutil.net_connections()` - Cross-platform compatibility
2. **Fallback**: `netstat -tulpn` - System command fallback
3. **Smart Caching**: 2-second cache for optimal performance

### ⚡ Performance Features
- **Smart Caching** - 2-second port information cache
- **Query Debouncing** - 0.5s debounce prevents excessive calls
- **Result Limiting** - Maximum 15 results for UI performance
- **Background Scanning** - Non-blocking port discovery

### 🛡️ Security & Safety
- **Permission Validation** - Graceful handling of restricted processes
- **Process Verification** - Existence checks before termination
- **Clear Error Messages** - User-friendly feedback for failures
- **Safe Defaults** - Graceful termination (SIGTERM) by default

## 🚨 Troubleshooting

<table>
<tr>
<td width="50%">

### 🔧 **Extension Not Loading**
1. **Check psutil**: `python -c "import psutil"`
2. **Verify permissions** in extension directory
3. **Check ULauncher logs** for error messages
4. **Restart ULauncher** after installation

### 🔒 **Permission Errors**
- System processes need elevated privileges
- Extension shows clear error messages
- Run target processes with user permissions
- Use `sudo` for system processes if needed

</td>
<td width="50%">

### 🔍 **No Ports Showing**
1. **Verify active ports**: `netstat -tulpn`
2. **Check "Show System Ports"** setting
3. **Try different search terms**
4. **Use `port all`** to see system ports
5. **Check if processes are listening**

### ⚠️ **Common Issues**
- **Empty results**: Try `port all` or `port system`
- **Permission denied**: Some processes need sudo
- **Extension crashes**: Check ULauncher logs
- **Slow performance**: Reduce result limit

</td>
</tr>
</table>

## 🤝 Contributing

We welcome contributions! Here's how to get started:

1. **Fork** the repository
2. **Create** a feature branch: `git checkout -b feature-name`
3. **Make** your changes and test thoroughly
4. **Submit** a pull request with a clear description

### 🎯 Contribution Areas
- 🐛 Bug fixes and improvements
- ✨ New features and enhancements
- 📚 Documentation improvements
- 🧪 Testing and quality assurance

## 📄 License

This project is licensed under the **MIT License** - see the [LICENSE](https://github.com/Adii-5442/ulauncher-portKiller/blob/main/LICENSE) file for details.

## 💬 Support

Need help? Here's where to get it:

<table>
<tr>
<td width="50%">

### 🆘 **Getting Help**
1. **Check** the troubleshooting section above
2. **Review** ULauncher logs for error details
3. **Open** an issue with detailed information
4. **Search** existing issues first

</td>
<td width="50%">

### 🐛 **Reporting Issues**
- **Describe** the problem clearly
- **Include** system information
- **Attach** relevant logs
- **Provide** steps to reproduce

</td>
</tr>
</table>

---

<div align="center">

### ⚠️ **Important Warning**

This extension can terminate system processes. **Use with caution** and ensure you understand what processes you're killing to avoid system instability.

**Made with ❤️ for the ULauncher community**

[![GitHub stars](https://img.shields.io/github/stars/Adii-5442/ulauncher-portKiller?style=social)](https://github.com/Adii-5442/ulauncher-portKiller)
[![GitHub forks](https://img.shields.io/github/forks/Adii-5442/ulauncher-portKiller?style=social)](https://github.com/Adii-5442/ulauncher-portKiller)

</div>
