#!/usr/bin/env python3
"""
receiver_router.py - Receptor simples no Router (/dev/ttyUSB1).

Escuta e exibe pacotes enviados pelo Coordinator.
Use em conjunto com sender_coordinator.py ou test_coordinator_to_router.py.

Uso:
    python3 tests/receiver_router.py
"""

import sys
import os
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from config.xbee_config import ROUTER_PORT, BAUD_RATE
from digi.xbee.devices import XBeeDevice


def on_data_received(xbee_message):
    ts = time.time()
    data = xbee_message.data.decode('utf-8', errors='replace')
    remote_addr = xbee_message.remote_device.get_64bit_addr()
    print(f"[{ts:.3f}] De {remote_addr}: {data}")


def main():
    device = XBeeDevice(ROUTER_PORT, BAUD_RATE)

    try:
        print(f"Abrindo Router em {ROUTER_PORT}...")
        device.open()
        print(f"Endereco local: {device.get_64bit_addr()}")
        print("\nEscutando pacotes... (Ctrl+C para parar)\n")

        device.add_data_received_callback(on_data_received)

        while True:
            time.sleep(0.1)

    except KeyboardInterrupt:
        print("\nReceptor encerrado.")

    except Exception as e:
        print(f"[ERRO] {e}")

    finally:
        if device is not None and device.is_open():
            device.close()


if __name__ == "__main__":
    main()
