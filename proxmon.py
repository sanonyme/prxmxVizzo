import streamlit as st
from proxmoxer import ProxmoxAPI
import time, json, os
import pandas as pd
from datetime import datetime
from collections import defaultdict

# ================= CONFIG =================
PROXMOX_HOST = "yourProxmoxHost" #example: 192.168.1.150
USERNAME = "root@pam" #example: root@pam
PASSWORD = "adminadmin" #example: admin
VERIFY_SSL = False
REFRESH_INTERVAL = 5  # seconds
USAGE_FILE = "usage_history.json" #example: usage_history.json
MAX_DAYS = 30      # days to keep in JSON
# ==========================================

st.set_page_config(
    page_title="Proxmox Dashboard",
    layout="wide",
    page_icon="⚙️"
)

# ================= DARK THEME CSS =================
st.markdown("""
    <style>
    .stDataFrame div.row_widget.stDataFrame {background-color: #1e1e1e !important; color: #f0f0f0;}
    .stMetric {background-color: #2a2a2a !important; padding: 10px; border-radius: 10px;}
    </style>
""", unsafe_allow_html=True)

# ================= PROXMOX CONNECTION =================
@st.cache_resource
def connect_proxmox():
    return ProxmoxAPI(PROXMOX_HOST, user=USERNAME, password=PASSWORD, verify_ssl=VERIFY_SSL)

proxmox = connect_proxmox()

# ================= USAGE HISTORY =================
def load_json(file_path):
    if os.path.exists(file_path):
        with open(file_path, "r") as f:
            return json.load(f)
    return {}

def save_json(data, file_path):
    with open(file_path, "w") as f:
        json.dump(data, f, indent=2)

usage_history = load_json(USAGE_FILE)

# ================= UI =================
st.title("⚡ Proxmox Dashboard")
st.caption("Live CPU, Memory, Storage, Network per VM/LXC with daily logs.")
st.markdown("---")
placeholder = st.empty()

# ================= MAIN LOOP =================
while True:
    all_data = []
    now_ts = datetime.now().strftime("%H:%M:%S")

    for node in proxmox.nodes.get():
        node_name = node["node"]

        try:
            qemu_vms = proxmox.nodes(node_name).qemu.get()
            lxc_cts = proxmox.nodes(node_name).lxc.get()
        except Exception:
            continue

        for item in qemu_vms + lxc_cts:
            vmid = item["vmid"]
            name = item.get("name", f"VM-{vmid}")
            status = item.get("status", "unknown")

            # Get current stats
            try:
                res = proxmox.nodes(node_name).qemu(vmid).status.current.get() if "qmpstatus" in item else proxmox.nodes(node_name).lxc(vmid).status.current.get()
                cpu = round(res["cpu"] * 100, 2)
                mem_used = round(res["mem"] / (1024**2), 2)
                mem_total = round(res["maxmem"] / (1024**2), 2)
                mem_pct = round((res["mem"] / res["maxmem"]) * 100, 2) if res["maxmem"] else 0
                net_in = res.get("netin", 0)
                net_out = res.get("netout", 0)
                disk_used = round(res.get("disk",0)/(1024**3),2)
                disk_total = round(res.get("maxdisk",0)/(1024**3),2)
                disk_pct = round((res.get("disk",0)/res.get("maxdisk",1))*100,2)
            except Exception:
                continue

            # ================= PERSISTENT NETWORK =================
            vm_data = usage_history.get(str(vmid), {"last_netin": net_in, "last_netout": net_out, "days": {}})
            vm_data.setdefault("last_netin", net_in)
            vm_data.setdefault("last_netout", net_out)
            vm_data.setdefault("days", {})

            last_netin = vm_data["last_netin"]
            last_netout = vm_data["last_netout"]

            delta_in = max(0, net_in - last_netin)
            delta_out = max(0, net_out - last_netout)

            today = datetime.now().strftime("%Y-%m-%d")
            if today not in vm_data["days"]:
                vm_data["days"][today] = {"netin": 0, "netout": 0}
            vm_data["days"][today]["netin"] += delta_in
            vm_data["days"][today]["netout"] += delta_out

            # Cleanup old days
            sorted_days = sorted(vm_data["days"].keys())
            if len(sorted_days) > MAX_DAYS:
                for old_day in sorted_days[:-MAX_DAYS]:
                    del vm_data["days"][old_day]

            vm_data["last_netin"] = net_in
            vm_data["last_netout"] = net_out
            usage_history[str(vmid)] = vm_data

            in_rate = delta_in / REFRESH_INTERVAL
            out_rate = delta_out / REFRESH_INTERVAL

            all_data.append({
                "Node": node_name,
                "VMID": vmid,
                "Name": name,
                "Status": status,
                "CPU (%)": cpu,
                "Memory (%)": mem_pct,
                "Memory Used (MB)": mem_used,
                "Memory Total (MB)": mem_total,
                "Disk (%)": disk_pct,
                "Disk Used (GB)": disk_used,
                "Disk Total (GB)": disk_total,
                "Net In (KB/s)": round(in_rate/1024,2),
                "Net Out (KB/s)": round(out_rate/1024,2),
                "Today In (MB)": round(vm_data["days"][today]["netin"]/(1024**2),2),
                "Today Out (MB)": round(vm_data["days"][today]["netout"]/(1024**2),2),
                "Today Total (MB)": round((vm_data["days"][today]["netin"] + vm_data["days"][today]["netout"])/(1024**2),2)
            })

    save_json(usage_history, USAGE_FILE)

    df = pd.DataFrame(all_data)

    with placeholder.container():
        # ===== Cluster Summary =====
        st.subheader("📊 Cluster Summary")
        col1, col2, col3, col4, col5, col6 = st.columns(6)
        with col1: st.metric("🧮 Avg CPU (%)", f"{df['CPU (%)'].mean():.2f}")
        with col2: st.metric("💾 Avg Memory (%)", f"{df['Memory (%)'].mean():.2f}")
        with col3: st.metric("💽 Avg Disk (%)", f"{df['Disk (%)'].mean():.2f}")
        total_in = df['Today In (MB)'].sum()
        total_out = df['Today Out (MB)'].sum()
        with col4: st.metric("🌐 Total In (MB/day)", f"{total_in:.2f}")
        with col5: st.metric("📤 Total Out (MB/day)", f"{total_out:.2f}")
        with col6: st.metric("📦 Total Consumption (MB/day)", f"{(total_in + total_out):.2f}")

        st.markdown("---")
        # ===== Per VM Table =====
        st.subheader("💻 Per VM / Container Statistics")
        def color_load(val):
            if isinstance(val,(int,float)):
                if val>80: color="#ff4b4b"
                elif val>50: color="#ffcc00"
                else: color="#4caf50"
                return f"color:{color}; font-weight:bold;"
            return ""
        st.dataframe(df.style.map(color_load, subset=["CPU (%)","Memory (%)","Disk (%)"]), use_container_width=True, hide_index=True)

        # ===== Daily Network Log =====
        daily_summary = {}
        for vmid, vmdata in usage_history.items():
            for day, data in vmdata["days"].items():
                if day not in daily_summary:
                    daily_summary[day] = {"netin":0,"netout":0}
                daily_summary[day]["netin"] += data["netin"]
                daily_summary[day]["netout"] += data["netout"]

        daily_df = pd.DataFrame([{
            "Date": day,
            "Total In (MB)": round(d["netin"]/(1024**2),2),
            "Total Out (MB)": round(d["netout"]/(1024**2),2),
            "Total Consumption (MB)": round((d["netin"]+d["netout"])/(1024**2),2)
        } for day,d in sorted(daily_summary.items())])

        st.subheader("📅 Daily Network Consumption Log")
        st.dataframe(daily_df, use_container_width=True)

    time.sleep(REFRESH_INTERVAL)
