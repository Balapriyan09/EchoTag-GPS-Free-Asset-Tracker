# Raspberry Pi gateway

The UDP listener receives JSON packets from Anchor A on port 5005, retains up to 30 packets, extracts rolling RF features, runs the trained zone/obstacle/log-distance models, and publishes per-anchor MQTT payloads.

The model files are expected in the sibling Machine_Learning directory. Generate them by following Machine_Learning/README.md.

Run from the repository root:

    python Gateway/echotag_gateway.py

udp_test_sender.py sends a synthetic local packet to 127.0.0.1:5005. It is useful for checking the UDP receive path, but it does not validate LoRa reception, relay timing, or RF measurements.

Security: the source uses broker.hivemq.com on unencrypted MQTT port 1883 without broker authentication. Messages and topic should be treated as public. Use a private broker with TLS and authentication for non-demo deployments.