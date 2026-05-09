#!/usr/bin/env python3
"""
reset_xbees.py - Reinicia ambos os modulos XBee via comando AT FR.

Use apos alteracoes de configuracao para forcjar reassociacao da rede.

Uso:
    python3 tools/reset_xbees.py
"""

import sys
import os
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from config.xbee_config import COORDINATOR_PORT, ROUTER_PORT, BAUD_RATE
from digi.xbee.devices import XBeeDevice


def reset(name, port):
    device = XBeeDevice(port, BAUD_RATE)

    try:
        print(f"Resetando {name} em {port}...")
        device.open()
        device.set_parameter("FR", bytearray([]))
        print(f"[OK] {name} resetado.")
        time.sleep(3)

    except Exception as e:
        print(f"[ERRO] {name}: {e}")

    finally:
        if device is not None and device.is_open():
            device.close()


def main():
    reset("Coordinator", COORDINATOR_PORT)
    time.sleep(5)

    reset("Router", ROUTER_PORT)
    time.sleep(5)

    print("\n[OK] Reset concluido. Aguarde alguns segundos antes de verificar a rede.")


if __name__ == "__main__":
    main()
