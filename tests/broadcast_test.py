#!/usr/bin/env python3
"""
broadcast_test.py - Envia pacotes broadcast a partir do Coordinator.

Qualquer no na rede pode receber os pacotes.
Use receiver_router.py no outro terminal para verificar.

Uso:
    python3 tests/broadcast_test.py
"""

import sys
import os
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from config.xbee_config import COORDINATOR_PORT, BAUD_RATE
from digi.xbee.devices import XBeeDevice

INTERVAL_S = 1.0


def main():
    device = XBeeDevice(COORDINATOR_PORT, BAUD_RATE)

    try:
        print(f"Abrindo Coordinator em {COORDINATOR_PORT}...")
        device.open()
        print(f"Endereco local: {device.get_64bit_addr()}")
        print("\nEnviando broadcast... (Ctrl+C para parar)\n")

        seq = 0
        while True:
            seq += 1
            msg = f"BROADCAST;SEQ={seq:06d};TS={time.time():.6f};FROM=COORDINATOR"
            device.send_data_broadcast(msg)
            print(f"[OK] SEQ={seq:06d}: {msg}")
            time.sleep(INTERVAL_S)

    except KeyboardInterrupt:
        print("\nBroadcast encerrado.")

    except Exception as e:
        print(f"[ERRO] {e}")

    finally:
        if device is not None and device.is_open():
            device.close()


if __name__ == "__main__":
    main()
