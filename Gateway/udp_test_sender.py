import socket
import json
import time

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

packet = {
    "tag_id": "ECHOTAG_01",
    "packet_number": 25,
    "motion": "MOVING",
    "anchors": {
        "A": {"seen": True, "rssi": -61, "snr": 9.5, "pdr": 100.0, "missed": 0},
        "B": {"seen": True, "rssi": -72, "snr": 8.5, "pdr": 100.0, "missed": 0},
        "C": {"seen": True, "rssi": -83, "snr": 5.2, "pdr": 98.5, "missed": 1}
    }
}

while True:
    sock.sendto(json.dumps(packet).encode(), ("127.0.0.1", 5005))
    print("sent test UDP packet")
    time.sleep(1)