# ⚡ Proxmox Dashboard - PrxmxVizzo

A real-time monitoring dashboard for Proxmox VE that provides comprehensive statistics for virtual machines and LXC containers with historical network usage tracking.

## 📋 Overview

ProxmoxVizzo is a Streamlit-based dashboard that connects to your Proxmox VE cluster and displays live resource usage statistics. It tracks CPU, memory, disk, and network metrics for all VMs and containers, with persistent daily network consumption logs.

## ✨ Features

- **Real-time Monitoring**: Live updates every 5 seconds for all VMs and containers
- **Cluster Summary**: Aggregated statistics showing average CPU, memory, and disk usage across your entire cluster
- **Per-VM Statistics**: Detailed resource usage for each virtual machine and container
  - CPU usage percentage
  - Memory usage (MB and percentage)
  - Disk usage (GB and percentage)
  - Real-time network throughput (KB/s)
  - Daily network consumption (MB)
- **Daily Network Logs**: Historical tracking of network consumption for up to 30 days
- **Color-Coded Alerts**: Visual indicators for resource usage levels
  - 🟢 Green: < 50% usage (healthy)
  - 🟡 Yellow: 50-80% usage (moderate)
  - 🔴 Red: > 80% usage (critical)
- **Dark Theme**: Modern dark UI with enhanced visibility
- **Persistent Data**: Network usage history stored in JSON format

## 🚀 Installation

### Prerequisites

- Python 3.7 or higher
- Access to a Proxmox VE server
- Valid Proxmox credentials with monitoring permissions

### Setup

1. **Clone or download this repository:**
   ```bash
   git clone <your-repo-url>
   cd prxmxVizzo
   ```

2. **Install required dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure your Proxmox connection:**
   
   Edit the configuration section in `proxmon.py` (lines 8-15):
   ```python
   PROXMOX_HOST = "192.168.10.215"    # Your Proxmox server IP
   USERNAME = "root@pam"               # Your Proxmox username
   PASSWORD = "adminadmin"             # Your Proxmox password
   VERIFY_SSL = False                  # Set to True if using valid SSL cert
   REFRESH_INTERVAL = 5                # Refresh rate in seconds
   MAX_DAYS = 30                       # Days of history to keep
   ```

   ⚠️ **Security Note**: For production use, consider using environment variables or a secure configuration file instead of hardcoding credentials.

## 🎯 Usage

### Running the Dashboard

Start the application with:

```bash
streamlit run proxmon.py
```

The dashboard will automatically open in your default browser at `http://localhost:8501`

### Dashboard Sections

#### 1. Cluster Summary
Displays aggregated metrics across all nodes:
- Average CPU usage
- Average memory usage
- Average disk usage
- Total daily network input
- Total daily network output
- Total daily consumption

#### 2. Per VM/Container Statistics
A comprehensive table showing:
- Node name
- VM/Container ID
- Name
- Status (running/stopped)
- Real-time CPU, memory, and disk metrics
- Network throughput rates
- Today's cumulative network usage

#### 3. Daily Network Consumption Log
Historical view of network usage per day:
- Date
- Total incoming traffic
- Total outgoing traffic
- Total consumption

## 📊 Data Persistence

Network usage data is stored in `usage_history.json` and includes:
- Last known network counters for each VM/container
- Daily aggregated network consumption
- Automatic cleanup of data older than 30 days (configurable)

The file is updated every refresh cycle and persists across application restarts.

## 🔧 Configuration Options

| Parameter | Default | Description |
|-----------|---------|-------------|
| `PROXMOX_HOST` | "192.168.10.215" | IP address or hostname of your Proxmox server |
| `USERNAME` | "root@pam" | Proxmox username with monitoring permissions |
| `PASSWORD` | "adminadmin" | Proxmox password |
| `VERIFY_SSL` | False | Enable SSL certificate verification |
| `REFRESH_INTERVAL` | 5 | Seconds between data updates |
| `USAGE_FILE` | "usage_history.json" | File path for storing usage history |
| `MAX_DAYS` | 30 | Maximum days of history to retain |

## 🛠️ Technical Details

### Dependencies

- **streamlit**: Web application framework
- **proxmoxer**: Proxmox VE API client
- **pandas**: Data manipulation and display
- **Python standard library**: time, json, os, datetime, collections

### Resource Calculations

- **CPU**: Percentage of allocated CPU cores
- **Memory**: Usage shown in MB and percentage of allocated RAM
- **Disk**: Usage shown in GB and percentage of allocated storage
- **Network**: 
  - Rates calculated as delta between measurements divided by refresh interval
  - Daily consumption tracked cumulatively with counter reset detection
  - Stored values persist across restarts

### API Usage

The application uses the Proxmoxer library to connect to the Proxmox VE API:
- Polls `/api2/json/nodes/{node}/qemu/{vmid}/status/current` for QEMU VMs
- Polls `/api2/json/nodes/{node}/lxc/{vmid}/status/current` for LXC containers
- Automatically discovers all nodes in the cluster

## 🐛 Troubleshooting

### Connection Issues

**Problem**: Cannot connect to Proxmox server

**Solutions**:
- Verify the `PROXMOX_HOST` IP address is correct
- Check that the Proxmox server is reachable: `ping <PROXMOX_HOST>`
- Ensure your firewall allows connections to port 8006
- Try setting `VERIFY_SSL = False` if using self-signed certificates

### Authentication Errors

**Problem**: Login failed or permission denied

**Solutions**:
- Verify username format is correct (e.g., `root@pam`, `user@pve`)
- Check password is correct
- Ensure the user has sufficient permissions to view VM statistics

### Missing Data

**Problem**: Some VMs don't show statistics

**Solutions**:
- Ensure VMs are running (stopped VMs won't have statistics)
- Check that the QEMU guest agent is installed and running in VMs for full metrics
- Verify your user has permissions to view all VMs/containers

### High CPU Usage

**Problem**: Dashboard consuming too much CPU

**Solutions**:
- Increase `REFRESH_INTERVAL` to reduce polling frequency
- Reduce the number of monitored VMs if possible
- Check for network latency to the Proxmox server

## 📝 License

This project is provided as-is for monitoring Proxmox VE infrastructure.

## 🤝 Contributing

Contributions, issues, and feature requests are welcome!

## ⚠️ Security Considerations

- **Never commit credentials**: Remove or use environment variables for production
- **Network security**: Ensure the dashboard is not exposed to untrusted networks
- **SSL verification**: Enable `VERIFY_SSL = True` with proper certificates in production
- **User permissions**: Use a dedicated monitoring user with read-only permissions instead of root
- **Access control**: Consider adding authentication to the Streamlit dashboard

## 📚 Additional Resources

- [Proxmox VE Documentation](https://pve.proxmox.com/pve-docs/)
- [Proxmoxer API Documentation](https://pypi.org/project/proxmoxer/)
- [Streamlit Documentation](https://docs.streamlit.io/)

---

**Made with ❤️ for Proxmox administrators**

