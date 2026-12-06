from scapy.all import sniff, IP, TCP, UDP
from datetime import datetime
import csv
import os

print("IDS Real-Time Network Monitoring Started")

LOG_FILE = "network_logs.csv"

# Create CSV file
if not os.path.exists(LOG_FILE):
    with open(LOG_FILE, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([
            "Time",
            "Source IP",
            "Destination IP",
            "Protocol",
            "Source Port",
            "Destination Port",
            "Packet Size"
        ])


def packet_callback(packet):

    if IP in packet:

        src_ip = packet[IP].src
        dst_ip = packet[IP].dst

        protocol = "OTHER"
        src_port = 0
        dst_port = 0

        if TCP in packet:
            protocol = "TCP"
            src_port = packet[TCP].sport
            dst_port = packet[TCP].dport

        elif UDP in packet:
            protocol = "UDP"
            src_port = packet[UDP].sport
            dst_port = packet[UDP].dport

        packet_size = len(packet)

        current_time = datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        print("\nNetwork Traffic Detected")
        print("Source IP:", src_ip)
        print("Destination IP:", dst_ip)
        print("Protocol:", protocol)
        print("Packet Size:", packet_size)

        with open(LOG_FILE, "a", newline="") as file:
            writer = csv.writer(file)

            writer.writerow([
                current_time,
                src_ip,
                dst_ip,
                protocol,
                src_port,
                dst_port,
                packet_size
            ])


try:
    sniff(
        filter="ip",
        prn=packet_callback,
        store=False
    )

except KeyboardInterrupt:
    print("\nNetwork Monitoring Stopped")