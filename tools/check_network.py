#!/usr/bin/env python3
"""
check_network.py - Verifica o estado da rede de ambos os modulos XBee.

Uso:
    python3 tools/check_network.py
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from config.xbee_config import COORDINATOR_PORT, ROUTER_PORT, BAUD_RATE
from config.utils import print_param_safe
from digi.xbee.devices import XBeeDevice

DEVICES = {
    "Coordinator": COORDINATOR_PORT,
    "Router": ROUTER_PORT,
}

PARAMS = ["AI", "CH", "ID", "SC", "CE", "AP", "BD", "SH", "SL", "DH", "DL"]
PARAMS_OPTIONAL = ["OP", "OI"]


def check_device(name, port):
    print(f"\n{'=' * 50}")
    print(f"{name} em {port}")
    print('=' * 50)

    device = XBeeDevice(port, BAUD_RATE)

    try:
        device.open()

        for param in PARAMS:
            print_param_safe(device, param)

        for param in PARAMS_OPTIONAL:
            print_param_safe(device, param)

    except Exception as e:
        print(f"[ERRO] Nao foi possivel abrir {port}: {e}")

    finally:
        if device is not None and device.is_open():
            device.close()


def main():
    for name, port in DEVICES.items():
        check_device(name, port)
    print()


if __name__ == "__main__":
    main()
