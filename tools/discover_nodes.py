#!/usr/bin/env python3
"""
discover_nodes.py - Descobre nos na rede a partir do Coordinator.

Uso:
    python3 tools/discover_nodes.py
"""

import sys
import os
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from config.xbee_config import COORDINATOR_PORT, BAUD_RATE
from digi.xbee.devices import XBeeDevice


def main():
    device = XBeeDevice(COORDINATOR_PORT, BAUD_RATE)

    try:
        print(f"Abrindo Coordinator em {COORDINATOR_PORT}...")
        device.open()

        print(f"Endereco local: {device.get_64bit_addr()}")

        network = device.get_network()
        print("\nIniciando descoberta de nos...")
        network.start_discovery_process()

        while network.is_discovery_running():
            time.sleep(0.5)

        devices = network.get_devices()

        if not devices:
            print("[AVISO] Nenhum no encontrado.")
        else:
            print(f"\nNos encontrados ({len(devices)}):\n")
            for remote in devices:
                addr64 = remote.get_64bit_addr()
                addr16 = remote.get_16bit_addr()
                ni = remote.get_node_id() or "N/A"
                print(f"  64-bit : {addr64}")
                print(f"  16-bit : {addr16}")
                print(f"  NI     : {ni}")
                print()

    except Exception as e:
        print(f"[ERRO] {e}")

    finally:
        if device is not None and device.is_open():
            device.close()


if __name__ == "__main__":
    main()
