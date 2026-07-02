FROM ubuntu:20.04
ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    net-tools \
    dnsutils \
    && pip3 install flask \
    && rm -rf /var/lib/apt/lists/*

COPY dns_c2.py /opt/dns/dns_c2.py
COPY start.sh /start.sh
RUN chmod +x /start.sh

EXPOSE 53/udp 8080
CMD ["/start.sh"]
