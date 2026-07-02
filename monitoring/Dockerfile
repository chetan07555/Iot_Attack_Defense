FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y \
    suricata \
    python3 \
    python3-pip \
    tcpdump \
    net-tools \
    curl \
    && pip3 install pyinotify watchdog \
    && rm -rf /var/lib/apt/lists/*

COPY suricata.yaml /etc/suricata/suricata.yaml
COPY iot-rules.rules /etc/suricata/rules/iot-rules.rules
COPY monitor.py /opt/monitor.py
COPY start.sh /start.sh
RUN chmod +x /start.sh

CMD ["/start.sh"]
