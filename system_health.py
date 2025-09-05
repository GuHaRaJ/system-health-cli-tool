import psutil
import time
import argparse
import platform
import logging
import sys
import os
from colorama import init, Fore, Style

# For alert beep (Windows-specific; fallback to print on others)
try:
    import winsound
except ImportError:
    winsound = None

init(autoreset=True)

def print_header():
    print(Fore.CYAN + Style.BRIGHT + "="*50)
    print(Fore.CYAN + Style.BRIGHT + "   🖥️  System Health Monitor v1.1")
    print(Fore.CYAN + Style.BRIGHT + f"   Platform: {platform.system()} {platform.release()}")
    print(Fore.CYAN + Style.BRIGHT + "="*50)

def print_stat(label, value, warning=False):
    icon = "⚠️ " if warning else "✅ "
    if warning:
        print(Fore.RED + f"{icon}{label}: {value}  [WARNING!]")
    else:
        print(Fore.GREEN + f"{icon}{label}: {value}")

def log_stat(message, args):
    """Helper function to log statistics if logging is enabled"""
    if args.logfile:
        logging.info(message)

def show_cpu(args):
    try:
        cpu = psutil.cpu_percent(interval=1)
        cores = psutil.cpu_count(logical=False)
        logical_cores = psutil.cpu_count(logical=True)
        warning = cpu > args.cpu_threshold
        
        stat_msg = f"CPU Usage: {cpu}% ({cores} cores, {logical_cores} threads)"
        print_stat("CPU Usage", f"{cpu}% ({cores} cores, {logical_cores} threads)", warning)
        log_stat(stat_msg + (" [WARNING]" if warning else ""), args)
        
        if warning and args.alert:
            trigger_alert("High CPU usage!")
        if args.verbose:
            print(Fore.BLUE + f"   Detailed: Load average: {psutil.getloadavg()}")
    except Exception as e:
        print(Fore.RED + f"❌ Error getting CPU info: {e}")
        log_stat(f"ERROR: CPU info - {e}", args)

def show_mem(args):
    try:
        mem = psutil.virtual_memory()
        swap = psutil.swap_memory()
        mem_used_gb = mem.used / (1024**3)
        mem_total_gb = mem.total / (1024**3)
        warning = mem.percent > args.mem_threshold
        
        stat_msg = f"Memory Usage: {mem_used_gb:.1f}GB / {mem_total_gb:.1f}GB ({mem.percent}%)"
        print_stat("Memory Usage", f"{mem_used_gb:.1f}GB / {mem_total_gb:.1f}GB ({mem.percent}%)", warning)
        log_stat(stat_msg + (" [WARNING]" if warning else ""), args)
        
        if warning and args.alert:
            trigger_alert("High memory usage!")
        if swap.total > 0:
            print(Fore.BLUE + f"   💾 Swap: {swap.used/(1024**3):.1f}GB / {swap.total/(1024**3):.1f}GB ({swap.percent}%)")
    except Exception as e:
        print(Fore.RED + f"❌ Error getting memory info: {e}")
        log_stat(f"ERROR: Memory info - {e}", args)

def show_disk(args):
    try:
        partitions = psutil.disk_partitions()
        for part in partitions:
            try:
                disk = psutil.disk_usage(part.mountpoint)
                disk_used_gb = disk.used / (1024**3)
                disk_total_gb = disk.total / (1024**3)
                disk_free_gb = disk.free / (1024**3)
                warning = disk.percent > args.disk_threshold
                print_stat(f"Disk ({part.mountpoint})", f"{disk_used_gb:.1f}GB / {disk_total_gb:.1f}GB ({disk.percent}%) - Free: {disk_free_gb:.1f}GB", warning)
                if warning and args.alert:
                    trigger_alert(f"High disk usage on {part.mountpoint}!")
            except PermissionError:
                if args.verbose:
                    print(Fore.YELLOW + f"⚠️ Skipping {part.mountpoint} (permission denied)")
    except Exception as e:
        print(Fore.RED + f"❌ Error getting disk info: {e}")

def show_net(args):
    try:
        net1 = psutil.net_io_counters()
        time.sleep(1)
        net2 = psutil.net_io_counters()
        sent = (net2.bytes_sent - net1.bytes_sent) / 1024
        recv = (net2.bytes_recv - net1.bytes_recv) / 1024
        print(Fore.YELLOW + f"🌐 Network: ⬆️ {sent:.1f}KB/s | ⬇️ {recv:.1f}KB/s")
        
        # Show total since boot
        total_sent = net2.bytes_sent / (1024**3)
        total_recv = net2.bytes_recv / (1024**3)
        print(Fore.BLUE + f"   📊 Total since boot: ⬆️ {total_sent:.1f}GB | ⬇️ {total_recv:.1f}GB")
        
        if args.verbose:
            interfaces = psutil.net_io_counters(pernic=True)
            for iface, stats in interfaces.items():
                print(Fore.BLUE + f"   {iface}: ⬆️ {stats.bytes_sent / (1024**2):.1f}MB | ⬇️ {stats.bytes_recv / (1024**2):.1f}MB")
    except Exception as e:
        print(Fore.RED + f"❌ Error getting network info: {e}")

def show_system_info(args):
    try:
        boot_time = psutil.boot_time()
        uptime = time.time() - boot_time
        uptime_hours = uptime / 3600
        print(Fore.MAGENTA + f"⏰ System Uptime: {uptime_hours:.1f} hours")
        
        battery = psutil.sensors_battery()
        if battery:
            battery_icon = "🔋" if battery.power_plugged else "🪫"
            print(Fore.MAGENTA + f"{battery_icon} Battery: {battery.percent}% ({'Charging' if battery.power_plugged else 'Discharging'})")
    except Exception as e:
        print(Fore.YELLOW + f"⚠️ Some system info unavailable: {e}")

def show_top_processes(args):
    try:
        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
            processes.append(proc.info)
        
        # Top 5 by CPU
        top_cpu = sorted(processes, key=lambda p: p['cpu_percent'] or 0, reverse=True)[:5]
        print(Fore.YELLOW + "🔝 Top 5 Processes by CPU:")
        for p in top_cpu:
            print(Fore.BLUE + f"   {p['name']} (PID: {p['pid']}): {p['cpu_percent']}% CPU")
        
        # Top 5 by Memory
        top_mem = sorted(processes, key=lambda p: p['memory_percent'] or 0, reverse=True)[:5]
        print(Fore.YELLOW + "🔝 Top 5 Processes by Memory:")
        for p in top_mem:
            print(Fore.BLUE + f"   {p['name']} (PID: {p['pid']}): {p['memory_percent']:.1f}% Memory")
    except Exception as e:
        print(Fore.RED + f"❌ Error getting top processes: {e}")

def trigger_alert(message):
    # Always print alert to console (even if logging)
    print(Fore.RED + Style.BRIGHT + f"🚨 ALERT: {message}")
    
    # Log the alert
    logging.info(f"ALERT: {message}")
    
    # Audio alerts
    try:
        if platform.system() == 'Windows':
            if winsound:
                winsound.Beep(1000, 500)  # 1000Hz for 0.5 seconds
            else:
                # Fallback: use print bell character
                print('\a')  # ASCII bell
        elif platform.system() == 'Darwin':  # macOS
            os.system('say "System Alert"')
        elif platform.system() == 'Linux':
            # Try different methods for Linux
            try:
                os.system('paplay /usr/share/sounds/alsa/Front_Left.wav 2>/dev/null')
            except:
                os.system('beep 2>/dev/null || echo -e "\a"')
        else:
            # Universal fallback
            print('\a')  # ASCII bell character
    except Exception as e:
        print(Fore.YELLOW + f"⚠️ Audio alert failed: {e}")

def main():
    parser = argparse.ArgumentParser(description="🖥️ System Health CLI Tool", 
                                     formatter_class=argparse.RawDescriptionHelpFormatter,
                                     epilog="""
Examples:
  python system_health.py                    # Show all stats once
  python system_health.py --cpu --mem        # Show CPU and memory only
  python system_health.py --all --interval 5 # Monitor every 5 seconds
  python system_health.py --info             # Show system info
  python system_health.py --top              # Show top processes
  python system_health.py --all --alert --cpu-threshold 90  # Alert on custom thresholds
  python system_health.py --logfile monitor.log --verbose   # Log to file with details
""")
    parser.add_argument('--cpu', action='store_true', help='Show CPU usage')
    parser.add_argument('--mem', action='store_true', help='Show Memory usage')
    parser.add_argument('--disk', action='store_true', help='Show Disk usage')
    parser.add_argument('--net', action='store_true', help='Show Network usage')
    parser.add_argument('--info', action='store_true', help='Show system info')
    parser.add_argument('--top', action='store_true', help='Show top processes')
    parser.add_argument('--all', action='store_true', help='Show all stats')
    parser.add_argument('--interval', type=int, default=0, help='Repeat every N seconds (0 = once)')
    parser.add_argument('--cpu-threshold', type=int, default=80, help='CPU alert threshold (%)')
    parser.add_argument('--mem-threshold', type=int, default=80, help='Memory alert threshold (%)')
    parser.add_argument('--disk-threshold', type=int, default=80, help='Disk alert threshold (%)')
    parser.add_argument('--alert', action='store_true', help='Trigger alerts on threshold breaches')
    parser.add_argument('--verbose', action='store_true', help='Enable verbose output')
    parser.add_argument('--logfile', type=str, help='Log output to this file')
    parser.add_argument('--version', action='version', version='System Health Monitor v1.1')
    args = parser.parse_args()

    # If no specific options are provided, show all stats
    if not any([args.cpu, args.mem, args.disk, args.net, args.info, args.top, args.all]):
        args.all = True

    # Set up logging if logfile is specified (but don't redirect stdout)
    if args.logfile:
        logging.basicConfig(
            filename=args.logfile, 
            level=logging.INFO, 
            format='%(asctime)s - %(message)s',
            filemode='a'
        )
        print(Fore.CYAN + f"📝 Logging to: {args.logfile}")

    def print_stats():
        if args.verbose:
            timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
            print(Fore.CYAN + f"📅 Timestamp: {timestamp}")
            # Also log the timestamp if logging is enabled
            if args.logfile:
                logging.info(f"Health check at {timestamp}")
        
        print_header()
        if args.all or args.cpu:
            show_cpu(args)
        if args.all or args.mem:
            show_mem(args)
        if args.all or args.disk:
            show_disk(args)
        if args.all or args.net:
            show_net(args)
        if args.all or args.info:
            show_system_info(args)
        if args.all or args.top:
            show_top_processes(args)
        print(Fore.CYAN + "="*50)

    if args.interval > 0:
        try:
            print(Fore.CYAN + f"🔄 Starting continuous monitoring (every {args.interval}s). Press Ctrl+C to stop.\n")
            while True:
                print_stats()
                print()
                time.sleep(args.interval)
        except KeyboardInterrupt:
            print(Fore.CYAN + "\n👋 Exiting System Health Monitor. Goodbye!")
    else:
        print_stats()

    # Clean up logging
    if args.logfile:
        sys.stdout.close()
        sys.stdout = sys.__stdout__  # Reset stdout

if __name__ == "__main__":
    main()
