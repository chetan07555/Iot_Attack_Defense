FROM ubuntu:20.04
ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    net-tools \
    curl \
    wget \
    && pip3 install flask \
    && rm -rf /var/lib/apt/lists/*

COPY c2_server.py /opt/c2/server.py
COPY bot.sh /opt/c2/bot.sh
COPY start.sh /start.sh
RUN chmod +x /start.sh

EXPOSE 8080
CMD ["/start.sh"]
