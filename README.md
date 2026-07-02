# IoT Botnet Security Lab

A complete IoT botnet simulation lab demonstrating attack simulation, 
detection, and autonomous defense.

## Attacks Simulated
- MQTT Topic Hijacking
- CVE-2024-3273 Command Injection + Botnet Formation
- DNS Covert Channel C2

## Detection
- Suricata IDS with custom IoT rules
- Isolation Forest ML anomaly detection

## Defense
- iptables IP blocking
- Docker container network isolation
- DNS sinkholing

## Setup
```bash
docker compose up -d
```

## Requirements
- Ubuntu Server 22.04
- Docker Engine 28+
- Docker Compose v2.24+
