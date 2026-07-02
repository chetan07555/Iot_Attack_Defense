import time
import json
import re
import os
from datetime import datetime

LOG_FILE = "/var/log/suricata/eve.json"
ALERT_LOG = "/var/log/suricata/alerts.log"

def parse_alert(line):
    try:
        event = json.loads(line)
        if event.get('event_type') == 'alert':
            return {
                'time': event.get('timestamp', ''),
                'src_ip': event.get('src_ip', ''),
                'dest_ip': event.get('dest_ip', ''),
                'alert': event.get('alert', {}).get('signature', ''),
                'severity': event.get('alert', {}).get('severity', 0)
            }
    except:
        pass
    return None

def classify_attack(alert_msg):
    if 'MQTT' in alert_msg:
        return 'MQTT_HIJACKING'
    elif 'CVE-2024-3273' in alert_msg or 'Base64 Command' in alert_msg:
        return 'COMMAND_INJECTION'
    elif 'DNS Covert' in alert_msg or 'DNS Subdomain' in alert_msg:
        return 'DNS_COVERT_CHANNEL'
    elif 'C2' in alert_msg:
        return 'BOTNET_C2'
    return 'UNKNOWN'

print("[*] IoT Threat Monitor active")
print(f"[*] Watching: {LOG_FILE}")
print("[*] Waiting for attacks...\n")

# Wait for log file
while not os.path.exists(LOG_FILE):
    time.sleep(2)

# Tail the eve.json log
with open(LOG_FILE, 'r') as f:
    f.seek(0, 2)  # Go to end of file
    while True:
        line = f.readline()
        if line:
            alert = parse_alert(line)
            if alert:
                attack_type = classify_attack(alert['alert'])
                print(f"[ALERT] {datetime.now().strftime('%H:%M:%S')}")
                print(f"  Type:     {attack_type}")
                print(f"  From:     {alert['src_ip']}")
                print(f"  To:       {alert['dest_ip']}")
                print(f"  Rule:     {alert['alert']}")
                print(f"  Severity: {alert['severity']}")
                print()
        else:
            time.sleep(0.5)
