#!/bin/bash
echo "[*] Starting IoT Security Monitor..."

# Start suricata in background
suricata -c /etc/suricata/suricata.yaml -i eth0 --pidfile /var/run/suricata.pid -D

sleep 3
echo "[*] Suricata started"

# Start Python monitor
python3 /opt/monitor.py
