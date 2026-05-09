#!/usr/bin/env python3
"""
configure_coordinator.py - Configura o modulo em /dev/ttyUSB0 como Coordinator.

Uso:
    python3 tools/configure_coordinator.py
"""

import sys
import os
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from config.xbee_config import COORDINATOR_PORT, BAUD_RATE, PAN_ID, COORDINATOR_NI
from config.utils import set_param_safe, print_param_safe
from digi.xbee.devices import XBeeDevice

SCAN_CHANNELS = "0200"


def main():
    device = XBeeDevice(COORDINATOR_PORT, BAUD_RATE)

    try:
        print(f"Abrindo {COORDINATOR_PORT} em {BAUD_RATE} bps...")
        device.open()

        print("\nConfigurando como COORDINATOR...\n")

        set_param_safe(device, "CE", bytearray([0x01]), "-> Coordinator (CE=1)")
        set_param_safe(device, "AP", bytearray([0x01]), "-> API mode sem escape")
        set_param_safe(device, "ID", bytearray.fromhex(PAN_ID), f"-> PAN ID {PAN_ID}")
        set_param_safe(device, "SC", bytearray.fromhex(SCAN_CHANNELS), "-> mascara de canais")
        set_param_safe(device, "BD", bytearray([0x06]), "-> 57600 bps")
        set_param_safe(device, "NI", COORDINATOR_NI.encode('utf-8'), f"-> NI={COORDINATOR_NI}")

        print("\nSalvando e aplicando...")
        device.write_changes()
        device.apply_changes()
        time.sleep(1)

        print("\nParametros apos configuracao:")
        for param in ["CE", "AP", "ID", "SC", "BD", "NI", "SH", "SL"]:
            print_param_safe(device, param)

        print("\n[OK] Coordinator configurado com sucesso.")

    except Exception as e:
        print(f"[ERRO] {e}")

    finally:
        if device is not None and device.is_open():
            device.close()
            print("Porta fechada.")


if __name__ == "__main__":
    main()
