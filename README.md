# 🖥️ System Health CLI Tool

A professional, cross-platform command-line tool to monitor system health with real-time statistics, configurable alerts, and comprehensive logging capabilities.

## ✨ Features

- 🎯 **CPU Monitoring** - Usage percentage with core/thread count and load averages
- 💾 **Memory Monitoring** - RAM and swap usage with configurable thresholds
- 💿 **Disk Monitoring** - Multi-partition storage usage and free space tracking
- 🌐 **Network Monitoring** - Real-time traffic, total usage, and per-interface stats
- 🔝 **Process Monitoring** - Top CPU and memory consuming processes
- ⏰ **System Info** - Uptime, battery status, and platform details
- 🚨 **Alert System** - Audio alerts with customizable thresholds
- 📝 **Logging** - File-based logging with timestamps (optional)
- 🎨 **Color-coded Output** - Professional CLI interface with status indicators
- 🔄 **Continuous Monitoring** - Real-time updates with custom intervals
- 🔧 **Selective Monitoring** - Granular control over displayed metrics
- 🖥️ **Cross-platform** - Works on Windows, Linux, and macOS

## 🚀 Usage

### Basic Usage
```bash
# Show all stats once (default) - NO LOGGING
python system_health.py

# Show specific stats - NO LOGGING
python system_health.py --cpu --mem --disk

# Show system information and top processes - NO LOGGING
python system_health.py --info --top
```

### Advanced Monitoring
```bash
# Continuous monitoring every 5 seconds - NO LOGGING
python system_health.py --all --interval 5

# Monitor with custom thresholds and alerts - NO LOGGING
python system_health.py --all --alert --cpu-threshold 90 --mem-threshold 85

# Verbose monitoring with logging - LOGS TO FILE
python system_health.py --all --verbose --logfile system_monitor.log

# Continuous monitoring with alerts and logging - LOGS TO FILE
python system_health.py --all --interval 10 --alert --verbose --logfile monitor.log
```

### Logging Examples
```bash
# Enable logging to file
python system_health.py --logfile monitor.log

# Check the log file
type monitor.log    # Windows
cat monitor.log     # Linux/macOS

# Example log output:
# 2024-09-05 10:30:15 - Health check at 2024-09-05 10:30:15
# 2024-09-05 10:30:15 - CPU Usage: 1.3% (12 cores, 20 threads)
# 2024-09-05 10:30:15 - Memory Usage: 8.5GB / 15.7GB (54.2%)
```

## 📊 Sample Output

```
==================================================
   🖥️  System Health Monitor v1.1
   Platform: Windows 10
==================================================
✅ CPU Usage: 15.2% (8 cores, 16 threads)
✅ Memory Usage: 8.2GB / 16.0GB (51.2%)
   💾 Swap: 0.0GB / 2.0GB (0.0%)
✅ Disk (C:\): 68.5GB / 243.2GB (28.2%) - Free: 174.7GB
✅ Disk (D:\): 45.1GB / 465.8GB (9.7%) - Free: 420.7GB
🌐 Network: ⬆️ 2.1KB/s | ⬇️ 15.3KB/s
   📊 Total since boot: ⬆️ 1.2GB | ⬇️ 5.8GB
⏰ System Uptime: 12.3 hours
🔋 Battery: 85% (Charging)
🔝 Top 5 Processes by CPU:
   chrome.exe (PID: 1234): 12.5% CPU
   python.exe (PID: 5678): 8.2% CPU
==================================================
```

## ⚙️ Command Line Options

| Option | Description |
|--------|-------------|
| `--cpu` | Show CPU usage only |
| `--mem` | Show memory usage only |
| `--disk` | Show disk usage only |
| `--net` | Show network traffic only |
| `--info` | Show system information only |
| `--top` | Show top processes only |
| `--all` | Show all statistics (default) |
| `--interval N` | Repeat every N seconds |
| `--cpu-threshold N` | Set CPU alert threshold (default: 80%) |
| `--mem-threshold N` | Set memory alert threshold (default: 80%) |
| `--disk-threshold N` | Set disk alert threshold (default: 80%) |
| `--alert` | Enable audio alerts for threshold breaches |
| `--verbose` | Show detailed information and timestamps |
| `--logfile FILE` | **Log output to specified file (NO LOGGING WITHOUT THIS)** |
| `--version` | Show version information |
| `--help` | Show help message |

## ⚠️ Alert System

The tool includes a sophisticated alert system that:
- 🔴 **Visual Warnings** - Red text and warning icons for threshold breaches
- 🔊 **Audio Alerts** - System beeps (Windows) or voice alerts (macOS)
- 📝 **Logging** - Persistent logging with timestamps for analysis (**Only when --logfile is specified**)
- ⚙️ **Configurable Thresholds** - Customize alert levels per metric

### Default Thresholds
- **CPU > 80%** - High CPU usage warning
- **Memory > 80%** - High memory usage warning  
- **Disk > 80%** - Low disk space warning

## 📝 Logging Behavior

**Important:** Logging is **optional** and only enabled when explicitly requested.

- **Without `--logfile`**: Output only to console (default behavior)
- **With `--logfile`**: Output to both console AND log file with timestamps
- **Log Format**: `YYYY-MM-DD HH:MM:SS - MESSAGE`
- **Log Location**: Specified file path (creates file if it doesn't exist)

```bash
# No logging (console only)
python system_health.py

# With logging (console + file)
python system_health.py --logfile health.log
```

## 🛠️ Requirements

- Python 3.7+
- psutil >= 5.9.0
- colorama >= 0.4.6

## 📁 Project Structure

```
system-health-cli-tool/
├── system_health.py      # Main application
├── requirements.txt      # Python dependencies
├── README.md            # Project documentation
└── LICENSE              # MIT License
```

## 🔧 Technical Features

- **Error Handling** - Graceful handling of permission errors and missing sensors
- **Cross-platform Compatibility** - Automatic platform detection and adaptation
- **Memory Efficient** - Minimal resource usage during monitoring
- **Extensible Design** - Easy to add new monitoring metrics
- **Production Ready** - Comprehensive logging and error reporting
- **Optional Logging** - Logs only when explicitly enabled with --logfile

## 📈 Use Cases

- **System Administration** - Monitor server health and performance
- **Development** - Track resource usage during application development
- **DevOps** - Integrate into monitoring workflows and scripts
- **Troubleshooting** - Identify performance bottlenecks and resource issues
- **Automation** - Use in scheduled tasks and monitoring pipelines

