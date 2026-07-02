import json
import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import classification_report
import pickle

# Load features
print("[*] Loading features...")
df = pd.read_csv('/tmp/features.csv')

# Feature columns for ML
FEATURE_COLS = [
    'dest_port', 'proto_tcp', 'proto_udp', 'proto_dns',
    'proto_http', 'proto_mqtt', 'bytes_toserver', 'bytes_toclient',
    'pkts_toserver', 'pkts_toclient', 'dns_query_len', 'dns_is_txt',
    'http_uri_len', 'http_has_base64', 'http_has_cgi', 'mqtt_no_auth'
]

X = df[FEATURE_COLS].fillna(0)
y = df['attack_type']

print(f"[*] Training on {len(X)} samples")
print(f"[*] Features: {FEATURE_COLS}\n")

# Train Isolation Forest
# contamination = fraction of anomalies expected
contamination = (df['attack_type'] != 'normal').sum() / len(df)
print(f"[*] Contamination rate: {contamination:.2f}")

model = IsolationForest(
    n_estimators=100,
    contamination=contamination,
    random_state=42
)
model.fit(X)

# Predict — -1 means anomaly, 1 means normal
predictions = model.predict(X)
scores = model.score_samples(X)

# Convert to binary
df['predicted_anomaly'] = (predictions == -1).astype(int)
df['anomaly_score'] = -scores  # Higher = more anomalous

# Results
print("\n[*] Detection Results:")
print(f"    Total anomalies detected: {df['predicted_anomaly'].sum()}")
print(f"    Actual attacks in data:   {(df['attack_type'] != 'normal').sum()}")

# Per attack type detection rate
print("\n[*] Detection rate per attack type:")
for attack in ['mqtt_hijacking', 'command_injection', 'dns_covert_channel']:
    subset = df[df['attack_type'] == attack]
    if len(subset) > 0:
        detected = subset['predicted_anomaly'].sum()
        rate = detected / len(subset) * 100
        print(f"    {attack:25s} {detected}/{len(subset)} ({rate:.0f}%)")

# Show top anomalies
print("\n[*] Top 10 highest anomaly scores:")
top = df.nlargest(10, 'anomaly_score')[['attack_type','anomaly_score','dest_port','proto_mqtt','proto_http','proto_dns','http_has_base64','mqtt_no_auth']]
print(top.to_string())

# Save model
with open('/tmp/iot_detector.pkl', 'wb') as f:
    pickle.dump(model, f)
print("\n[*] Model saved to /tmp/iot_detector.pkl")
