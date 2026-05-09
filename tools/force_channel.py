#!/usr/bin/env python3
"""
force_channel.py - Forca ambos os modulos para o canal CH = 0C.

Use este script se os modulos ficarem em canais diferentes apos reset
ou reconfiguracoes. CH diferente impede a comunicacao.

Uso:
    python3 tools/force_channel.py
"""

import sys
import os
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from config.xbee_config import (
    COORDINATOR_PORT, ROUTER_PORT, BAUD_RATE, PAN_ID, CHANNEL
)
from config.utils import set_param_safe, print_param_safe
from digi.xbee.devices import XBeeDevice

DEVICES = [
    ("Coordinator", COORDINATOR_PORT),
    ("Router", ROUTER_PORT),
]


def force_channel(name, port):
    device = XBeeDevice(port, BAUD_RATE)

    try:
        print(f"\nAbrindo {name} em {port}...")
        device.open()

        print("Canal atual:")
        print_param_safe(device, "CH")

        channel_byte = int(CHANNEL, 16)
        set_param_safe(device, "CH", bytearray([channel_byte]), f"-> 0x{CHANNEL}")
        set_param_safe(device, "ID", bytearray.fromhex(PAN_ID), f"-> PAN ID {PAN_ID}")
        set_param_safe(device, "AP", bytearray([0x01]), "-> API mode")
        set_param_safe(device, "BD", bytearray([0x06]), "-> 57600 bps")

        device.write_changes()
        device.apply_changes()
        time.sleep(1)

        print("Canal apos configuracao:")
        print_param_safe(device, "CH")

    except Exception as e:
        print(f"[ERRO] em {name}: {e}")

    finally:
        if device is not None and device.is_open():
            device.close()


def main():
    for name, port in DEVICES:
        force_channel(name, port)

    print(f"\n[OK] Canal 0x{CHANNEL} forcado em ambos os modulos.")
    print("Execute check_network.py para verificar.")


if __name__ == "__main__":
    main()
