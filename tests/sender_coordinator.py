#!/usr/bin/env python3
"""
sender_coordinator.py - Envia pacotes do Coordinator para o Router.

Usa descoberta automatica de nos para localizar o Router.
Use receiver_router.py no outro terminal para receber.

Uso:
    python3 tests/sender_coordinator.py
"""

import sys
import os
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from config.xbee_config import COORDINATOR_PORT, BAUD_RATE, ROUTER_ADDR, ROUTER_NI
from config.utils import discover_remote
from digi.xbee.devices import XBeeDevice

INTERVAL_S = 1.0


def main():
    device = XBeeDevice(COORDINATOR_PORT, BAUD_RATE)

    try:
        print(f"Abrindo Coordinator em {COORDINATOR_PORT}...")
        device.open()
        print(f"Endereco local: {device.get_64bit_addr()}\n")

        remote = discover_remote(device, ROUTER_ADDR, ROUTER_NI)

        if remote is None:
            print("[ERRO] Router nao encontrado.")
            return

        print(f"\nRouter localizado: {remote.get_64bit_addr()}")
        print("\nEnviando... (Ctrl+C para parar)\n")

        seq = 0
        while True:
            seq += 1
            msg = f"NODE=COORDINATOR;SEQ={seq:06d};TS={time.time():.6f}"
            try:
                device.send_data(remote, msg)
                print(f"[OK] SEQ={seq:06d}")
            except Exception as e:
                print(f"[FALHA] SEQ={seq:06d}: {e}")

            time.sleep(INTERVAL_S)

    except KeyboardInterrupt:
        print("\nTransmissao encerrada.")

    except Exception as e:
        print(f"[ERRO] {e}")

    finally:
        if device is not None and device.is_open():
            device.close()


if __name__ == "__main__":
    main()
