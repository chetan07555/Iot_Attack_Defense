FROM ubuntu:20.04
ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    net-tools \
    curl \
    && pip3 install flask \
    && rm -rf /var/lib/apt/lists/*

COPY victim_app.py /opt/victim/app.py
COPY start.sh /start.sh
RUN chmod +x /start.sh

EXPOSE 80
CMD ["/start.sh"]
