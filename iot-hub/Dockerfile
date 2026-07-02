FROM ubuntu:20.04
ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y \
    openssh-server \
    mosquitto \
    mosquitto-clients \
    python3 \
    python3-pip \
    net-tools \
    curl \
    && pip3 install flask paho-mqtt \
    && rm -rf /var/lib/apt/lists/*

RUN mkdir /var/run/sshd \
    && echo 'root:root' | chpasswd \
    && useradd -m admin && echo 'admin:admin' | chpasswd \
    && sed -i 's/#PermitRootLogin prohibit-password/PermitRootLogin yes/' /etc/ssh/sshd_config \
    && sed -i 's/#PasswordAuthentication yes/PasswordAuthentication yes/' /etc/ssh/sshd_config

COPY mosquitto.conf /etc/mosquitto/mosquitto.conf
COPY hub_app.py /opt/hub/app.py
COPY start.sh /start.sh
RUN chmod +x /start.sh

EXPOSE 22 1883 80
CMD ["/start.sh"]
