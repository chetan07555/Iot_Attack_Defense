import json
import pandas as pd
import numpy as np
from datetime import datetime

LOG_FILE = "/var/log/suricata/eve.json"

def extract_features(event):
    """Extract ML features from a Suricata eve.json event"""
    features = {
        'timestamp': 0,
        'src_ip_last_octet': 0,
        'dest_ip_last_octet': 0,
        'dest_port': 0,
        'proto_tcp': 0,
        'proto_udp': 0,
        'proto_dns': 0,
        'proto_http': 0,
        'proto_mqtt': 0,
        'bytes_toserver': 0,
        'bytes_toclient': 0,
        'pkts_toserver': 0,
        'pkts_toclient': 0,
        'dns_query_len': 0,
        'dns_is_txt': 0,
        'http_uri_len': 0,
        'http_has_base64': 0,
        'http_has_cgi': 0,
        'mqtt_no_auth': 0,
        'is_alert': 0,
        'attack_type': 'normal'
    }

    try:
        # Timestamp
        ts = event.get('timestamp', '')
        if ts:
            features['timestamp'] = datetime.fromisoformat(ts[:19]).timestamp()

        # IPs
        src = event.get('src_ip', '0.0.0.0')
        dst = event.get('dest_ip', '0.0.0.0')
        features['src_ip_last_octet'] = int(src.split('.')[-1]) if '.' in src else 0
        features['dest_ip_last_octet'] = int(dst.split('.')[-1]) if '.' in dst else 0
        features['dest_port'] = event.get('dest_port', 0)

        # Protocol
        proto = event.get('proto', '').lower()
        app_proto = event.get('app_proto', '').lower()
        features['proto_tcp'] = 1 if proto == 'tcp' else 0
        features['proto_udp'] = 1 if proto == 'udp' else 0
        features['proto_dns'] = 1 if app_proto == 'dns' else 0
        features['proto_http'] = 1 if app_proto == 'http' else 0
        features['proto_mqtt'] = 1 if app_proto == 'mqtt' else 0

        # Flow stats
        flow = event.get('flow', {})
        features['bytes_toserver'] = flow.get('bytes_toserver', 0)
        features['bytes_toclient'] = flow.get('bytes_toclient', 0)
        features['pkts_toserver'] = flow.get('pkts_toserver', 0)
        features['pkts_toclient'] = flow.get('pkts_toclient', 0)

        # DNS features
        if 'dns' in event:
            dns = event['dns']
            queries = dns.get('query', [])
            if queries:
                qname = queries[0].get('rrname', '')
                features['dns_query_len'] = len(qname)
                features['dns_is_txt'] = 1 if queries[0].get('rrtype') == 'TXT' else 0

        # HTTP features
        if 'http' in event:
            http = event['http']
            uri = http.get('url', '')
            features['http_uri_len'] = len(uri)
            features['http_has_base64'] = 1 if 'system=' in uri else 0
            features['http_has_cgi'] = 1 if 'cgi-bin' in uri else 0

        # MQTT features
        if 'mqtt' in event:
            mqtt = event['mqtt']
            connect = mqtt.get('connect', {})
            flags = connect.get('flags', {})
            features['mqtt_no_auth'] = 1 if not flags.get('username', True) else 0

        # Alert features
        if event.get('event_type') == 'alert':
            features['is_alert'] = 1
            sig = event.get('alert', {}).get('signature', '')
            if 'MQTT' in sig:
                features['attack_type'] = 'mqtt_hijacking'
            elif 'CVE' in sig or 'Base64' in sig or 'Command' in sig:
                features['attack_type'] = 'command_injection'
            elif 'DNS' in sig:
                features['attack_type'] = 'dns_covert_channel'
            elif 'C2' in sig or 'Bot' in sig:
                features['attack_type'] = 'botnet_c2'

    except Exception as e:
        pass

    return features

def load_events():
    """Load all events from eve.json"""
    events = []
    with open(LOG_FILE, 'r') as f:
        for line in f:
            try:
                event = json.loads(line.strip())
                features = extract_features(event)
                events.append(features)
            except:
                pass
    return pd.DataFrame(events)

if __name__ == '__main__':
    print("[*] Loading Suricata events...")
    df = load_events()
    print(f"[*] Total events loaded: {len(df)}")
    print(f"[*] Alert events: {df['is_alert'].sum()}")
    print(f"\n[*] Attack type distribution:")
    print(df['attack_type'].value_counts())
    print(f"\n[*] Feature preview:")
    print(df[df['is_alert']==1][['src_ip_last_octet','dest_port','proto_http','proto_mqtt','proto_dns','http_has_base64','mqtt_no_auth','dns_query_len','attack_type']].to_string())
    
    # Save to CSV
    df.to_csv('/tmp/features.csv', index=False)
    print(f"\n[*] Features saved to /tmp/features.csv")
