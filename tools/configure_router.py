#!/usr/bin/env python3
"""
configure_router.py - Configura o modulo em /dev/ttyUSB1 como Router.

Uso:
    python3 tools/configure_router.py
"""

import sys
import os
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from config.xbee_config import ROUTER_PORT, BAUD_RATE, PAN_ID, ROUTER_NI
from config.utils import set_param_safe, print_param_safe
from digi.xbee.devices import XBeeDevice

SCAN_CHANNELS = "0200"


def main():
    device = XBeeDevice(ROUTER_PORT, BAUD_RATE)

    try:
        print(f"Abrindo {ROUTER_PORT} em {BAUD_RATE} bps...")
        device.open()

        print("\nConfigurando como ROUTER...\n")

        set_param_safe(device, "CE", bytearray([0x00]), "-> Router (CE=0)")
        set_param_safe(device, "AP", bytearray([0x01]), "-> API mode sem escape")
        set_param_safe(device, "ID", bytearray.fromhex(PAN_ID), f"-> PAN ID {PAN_ID}")
        set_param_safe(device, "SC", bytearray.fromhex(SCAN_CHANNELS), "-> mascara de canais")
        set_param_safe(device, "BD", bytearray([0x06]), "-> 57600 bps")
        set_param_safe(device, "SM", bytearray([0x00]), "-> sleep desativado")
        set_param_safe(device, "NI", ROUTER_NI.encode('utf-8'), f"-> NI={ROUTER_NI}")

        print("\nSalvando e aplicando...")
        device.write_changes()
        device.apply_changes()
        time.sleep(1)

        print("\nParametros apos configuracao:")
        for param in ["CE", "AP", "ID", "SC", "BD", "SM", "NI", "SH", "SL", "DH", "DL"]:
            print_param_safe(device, param)

        print("\n[OK] Router configurado com sucesso.")

    except Exception as e:
        print(f"[ERRO] {e}")

    finally:
        if device is not None and device.is_open():
            device.close()
            print("Porta fechada.")


if __name__ == "__main__":
    main()
