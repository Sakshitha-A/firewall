# DockerCompose file victim .yml
version: "3.9"

networks:
  victim_net:
    driver: bridge
    ipam:
      config:
        - subnet: 10.0.0.0/24
  fw_net:
    driver: bridge
    ipam:
      config:
        - subnet: 192.168.0.0/24

services:
  victim:
    build: ./victim
    container_name: victim
    networks:
      victim_net:
        ipv4_address: 10.0.0.10

  decoy:
    build: ./decoy
    container_name: decoy
    cap_add:
      - NET_ADMIN
    networks:
      victim_net:
        ipv4_address: 10.0.0.1
      fw_net:
        ipv4_address: 192.168.0.1

  firewall:
    build: ./firewall
    container_name: firewall
    cap_add:
      - NET_ADMIN
    ports:
      - "8080:80"
      - "8443:443"
    networks:
      fw_net:
        ipv4_address: 192.168.0.10

# victim/Dockerfile

FROM ubuntu:22.04

RUN apt-get update && apt-get install -y \
    iproute2 iputils-ping curl tcpdump && \
    rm -rf /var/lib/apt/lists/*

CMD ["/bin/bash"]

# decoy/Dockerfile

FROM ubuntu:22.04

RUN apt-get update && apt-get install -y \
    iproute2 iputils-ping iptables iptables-persistent net-tools tcpdump snort && \
    rm -rf /var/lib/apt/lists/*

RUN echo "net.ipv4.ip_forward=1" >> /etc/sysctl.conf

RUN echo 'alert tcp any any -> any 6667 (msg:"Possible IRC attack"; sid:1000001;)' >> /etc/snort/rules/local.rules

CMD ["/bin/bash"]

# firewall/Dockerfile

FROM ubuntu:22.04

RUN apt-get update && apt-get install -y \
    iproute2 iputils-ping apache2 openssl tcpdump hping3 && \
    rm -rf /var/lib/apt/lists/*

RUN a2enmod ssl && a2ensite default-ssl

RUN openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
    -keyout /etc/ssl/private/apache-selfsigned.key \
    -out /etc/ssl/certs/apache-selfsigned.crt \
    -subj "/C=IN/ST=KA/L=Bangalore/O=FirewallLab/OU=IT/CN=firewall.local"

RUN sed -i 's|SSLCertificateFile.*|SSLCertificateFile /etc/ssl/certs/apache-selfsigned.crt|' /etc/apache2/sites-available/default-ssl.conf && \
    sed -i 's|SSLCertificateKeyFile.*|SSLCertificateKeyFile /etc/ssl/private/apache-selfsigned.key|' /etc/apache2/sites-available/default-ssl.conf

CMD service apache2 start && /bin/bash

#Running

docker-compose up -d --build
docker ps


### Test inside containers

#Victim → Firewall:

docker exec -it victim bash
ping 10.0.0.1
ping 192.168.0.10
curl http://192.168.0.10
curl -k https://192.168.0.10

#Firewall → simulate attack:
docker exec -it firewall bash
hping3 -S -p 6667 10.0.0.10 --flood


#Decoy → watch Snort alerts:
docker exec -it decoy bash
tail -f /var/log/snort/alert

#Block attacker dynamically:

iptables -A FORWARD -s <attacker_ip> -j DROP
