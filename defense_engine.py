import json
import time
import subprocess
import os
from datetime import datetime

LOG_FILE = "/var/log/suricata/eve.json"

blocked_ips = set()
isolated_containers = set()
sinkholed_domains = set()

def log(msg):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")

def block_ip(src_ip, reason):
    if src_ip in blocked_ips:
        return
    log(f"🛡️  BLOCKING IP {src_ip} — {reason}")
    subprocess.run(['iptables', '-I', 'FORWARD', '-s', src_ip, '-j', 'DROP'], 
                  capture_output=True)
    blocked_ips.add(src_ip)
    log(f"    iptables rule added: DROP all from {src_ip}")

def isolate_container(container, reason):
    if container in isolated_containers:
        return
    log(f"🔒 ISOLATING container {container} — {reason}")
    subprocess.run(['docker', 'network', 'disconnect', 
                   'iot-botnet-lab_iot-network', container],
                  capture_output=True)
    isolated_containers.add(container)
    log(f"    Container {container} disconnected from network")

def sinkhole_dns(domain, reason):
    if domain in sinkholed_domains:
        return
    log(f"🕳️  SINKHOLING domain {domain} — {reason}")
    with open('/etc/hosts', 'a') as f:
        f.write(f"\n127.0.0.1 {domain}  # sinkholed by IoT defense engine\n")
    sinkholed_domains.add(domain)
    log(f"    Domain {domain} redirected to 127.0.0.1")

def block_mqtt_topic(topic, reason):
    log(f"📡 BLOCKING MQTT topic {topic} — {reason}")
    # Add deny rule to mosquitto ACL
    acl_file = "/tmp/mqtt_acl_blocks.txt"
    with open(acl_file, 'a') as f:
        f.write(f"# Blocked: {reason}\n")
        f.write(f"deny topic {topic}\n")
    log(f"    MQTT topic {topic} added to block list")

def respond_to_alert(event):
    alert = event.get('alert', {})
    sig = alert.get('signature', '')
    src_ip = event.get('src_ip', '')
    dest_ip = event.get('dest_ip', '')

    # Map IP to container name
    ip_to_container = {
        '172.20.0.10': 'iot-camera',
        '172.20.0.11': 'iot-hub',
        '172.20.0.12': 'iot-sensor',
        '172.20.0.20': 'c2-server',
        '172.20.0.30': 'victim-server',
        '172.20.0.40': 'dns-server',
    }

    log(f"\n⚠️  ALERT: {sig}")
    log(f"   From: {src_ip} → To: {dest_ip}")

    if 'MQTT' in sig:
        log("   Attack type: MQTT HIJACKING")
        block_ip(src_ip, "MQTT unauthorized publish/subscribe")
        block_mqtt_topic("home/sensors/#", "wildcard subscription attack")

    elif 'CVE-2024-3273' in sig or 'Base64 Command' in sig or 'Command Injection' in sig:
        log("   Attack type: COMMAND INJECTION")
        block_ip(src_ip, "CVE-2024-3273 exploit attempt")
        container = ip_to_container.get(dest_ip, '')
        if container:
            isolate_container(container, "command injection victim")

    elif 'DNS Covert' in sig or 'DNS Subdomain' in sig or 'High Entropy' in sig:
        log("   Attack type: DNS COVERT CHANNEL")
        block_ip(src_ip, "DNS covert channel C2 communication")
        sinkhole_dns("c2.lab.local", "DNS covert channel C2 domain")

    elif 'C2' in sig or 'Bot' in sig:
        log("   Attack type: BOTNET C2")
        block_ip(src_ip, "Botnet C2 communication")
        container = ip_to_container.get(src_ip, '')
        if container:
            isolate_container(container, "confirmed bot")

def main():
    log("🚀 IoT Autonomous Defense Engine starting...")
    log(f"   Watching: {LOG_FILE}")
    log("   Ready to respond to attacks\n")

    while not os.path.exists(LOG_FILE):
        time.sleep(1)

    with open(LOG_FILE, 'r') as f:
        f.seek(0, 2)  # tail mode
        while True:
            line = f.readline()
            if line:
                try:
                    event = json.loads(line.strip())
                    if event.get('event_type') == 'alert':
                        respond_to_alert(event)
                except:
                    pass
            else:
                time.sleep(0.3)

if __name__ == '__main__':
    main()
