#!/usr/bin/env python3
"""
diagnose_coordinator.py - Le parametros AT do Coordinator (/dev/ttyUSB0).

Uso:
    python3 tools/diagnose_coordinator.py
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from config.xbee_config import COORDINATOR_PORT, BAUD_RATE, PARAMS_DIAGNOSTIC, PARAMS_OPTIONAL
from config.utils import print_param_safe
from digi.xbee.devices import XBeeDevice


def main():
    device = XBeeDevice(COORDINATOR_PORT, BAUD_RATE)

    try:
        print(f"Abrindo {COORDINATOR_PORT} em {BAUD_RATE} bps...")
        device.open()

        print(f"\nParametros do Coordinator ({COORDINATOR_PORT}):\n")
        for param in PARAMS_DIAGNOSTIC:
            print_param_safe(device, param)

        print("\nParametros opcionais (podem nao estar disponiveis neste firmware):")
        for param in PARAMS_OPTIONAL:
            print_param_safe(device, param)

    except Exception as e:
        print(f"[ERRO] {e}")

    finally:
        if device is not None and device.is_open():
            device.close()
            print("\nPorta fechada.")


if __name__ == "__main__":
    main()
