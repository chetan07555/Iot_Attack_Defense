#!/bin/bash
service ssh start
mosquitto -c /etc/mosquitto/mosquitto.conf -d
sleep 5
python3 /opt/hub/app.py
