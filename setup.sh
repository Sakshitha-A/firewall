Victim VM
  sudo ip addr flush dev eth0
  sudo ip addr add 10.0.0.10/24 dev eth0
  sudo ip link set eth0 up
  sudo ip route add default via 10.0.0.1

Decoy VM
  eth0 (vnet1):
    sudo ip addr flush dev eth0
    sudo ip addr add 10.0.0.1/24 dev eth0
    sudo ip link set eth0 up

  eth1 (vnet2):
    sudo ip addr flush dev eth1
    sudo ip addr add 192.168.0.1/24 dev eth1
    sudo ip link set eth1 up

Enable IP Forwarding
  sudo sysctl -w net.ipv4.ip_forward=1

To make it permanent:
  sudo nano /etc/sysctl.conf

Uncomment or add:
  net.ipv4.ip_forward=1

Then apply:
  sudo sysctl -p


Firewall VM
  sudo ip addr flush dev eth0
  sudo ip addr add 192.168.0.10/24 dev eth0
  sudo ip link set eth0 up
  sudo ip route add default via 192.168.0.1

NAT and Routing on Decoy VM
  sudo iptables -t nat -A POSTROUTING -o eth1 -j MASQUERADE
  sudo iptables -A FORWARD -i eth0 -o eth1 -j ACCEPT
  sudo iptables -A FORWARD -i eth1 -o eth0 -m state --state ESTABLISHED,RELATED -j ACCEPT

Save iptables rules permanently:
  sudo apt install iptables-persistent -y
  sudo netfilter-persistent save

Install Snort IDS on Decoy VM
  sudo apt update
  sudo apt install snort -y

During installation:
  • Choose monitored interface: eth0
  To edit configuration:
    sudo nano /etc/snort/snort.conf
  To test rule detection, add a basic rule:
    sudo nano /etc/snort/rules/local.rules
  Add:
    alert tcp any any -> any 6667 (msg:"Possible IRC attack"; sid:1000001;)

Restart Snort:
  sudo systemctl restart snort

Run in console (live view):
  sudo snort -A console -i eth0 -c /etc/snort/snort.conf


Install Apache on Firewall VM
  sudo apt update
  sudo apt install apache2 openssl -y

Enable SSL:
  sudo a2enmod ssl
  sudo a2ensite default-ssl

Generate Self-Signed SSL Certificate:
  sudo openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout /etc/ssl/private/apache-selfsigned.key \
  -out /etc/ssl/certs/apache-selfsigned.crt

Update SSL config:
  sudo nano /etc/apache2/sites-available/default-ssl.conf

Set:
  SSLCertificateFile /etc/ssl/certs/apache-selfsigned.crt
  SSLCertificateKeyFile /etc/ssl/private/apache-selfsigned.key

Restart Apache:
  sudo systemctl restart apache2


Step 7: Test Network Connectivity
On Victim VM:
  ping 10.0.0.1        # ping Decoy VM
  ping 192.168.0.10    # ping Firewall VM
  curl http://192.168.0.10
  curl https://192.168.0.10   # HTTPS test


Step 8: Generate Attack & Block
Install hping3 on Firewall VM:
  sudo apt install hping3 -y

Launch simulated attack:
  sudo hping3 -S -p 6667 10.0.0.10 --flood

Monitor on Decoy VM with Snort:
  sudo tail -f /var/log/snort/alert

Block traffic dynamically (can be scripted):
  sudo iptables -A FORWARD -s <attacker_ip> -j DROP

Or the interface and port:
  sudo iptables -A FORWARD -i eth1 -p tcp --dport 6667 -j DROP


Step 9: Monitor & Visualize
Capture packets:
  On Decoy VM:
    sudo tcpdump -i eth0
  On Victim VM:
    sudo tcpdump -i eth0

View Snort logs:
  sudo cat /var/log/snort/alert

View iptables rules:
  sudo iptables -L -v
