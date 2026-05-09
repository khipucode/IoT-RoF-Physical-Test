#!/usr/bin/env python3
"""
test_router_to_coordinator.py - Teste funcional: Router -> Coordinator (5 pacotes).

Use para verificar rapidamente se o enlace Router -> Coordinator esta funcionando.

Preparacao:
    Terminal 1: python3 tests/receiver_coordinator.py
    Terminal 2: python3 tests/test_router_to_coordinator.py

Uso:
    python3 tests/test_router_to_coordinator.py
"""

import sys
import os
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from config.xbee_config import ROUTER_PORT, BAUD_RATE, COORDINATOR_ADDR, COORDINATOR_NI
from config.utils import discover_remote
from digi.xbee.devices import XBeeDevice

NUM_PACKETS = 5
INTERVAL_S = 0.5


def main():
    device = XBeeDevice(ROUTER_PORT, BAUD_RATE)

    try:
        print(f"Abrindo Router em {ROUTER_PORT}...")
        device.open()
        print(f"Endereco local: {device.get_64bit_addr()}\n")

        remote = discover_remote(device, COORDINATOR_ADDR, COORDINATOR_NI)

        if remote is None:
            print("[ERRO] Coordinator nao encontrado. Verifique se os modulos estao ligados e no mesmo canal.")
            return

        print(f"\nCoordinator localizado: {remote.get_64bit_addr()}")
        print(f"\nEnviando {NUM_PACKETS} pacotes de teste...\n")

        successes = 0
        for i in range(1, NUM_PACKETS + 1):
            msg = f"TEST;SEQ={i:03d};FROM=ROUTER;MSG=Hello Coordinator"
            try:
                device.send_data(remote, msg)
                print(f"[OK]    Pacote {i}/{NUM_PACKETS}: {msg}")
                successes += 1
            except Exception as e:
                print(f"[FALHA] Pacote {i}/{NUM_PACKETS}: {e}")

            if i < NUM_PACKETS:
                time.sleep(INTERVAL_S)

        print(f"\nResultado: {successes}/{NUM_PACKETS} pacotes enviados com sucesso.")
        if successes == NUM_PACKETS:
            print("[OK] Enlace Router -> Coordinator funcionando corretamente.")
        else:
            print("[AVISO] Alguns pacotes falharam. Verifique a configuracao dos modulos.")

    except KeyboardInterrupt:
        print("\nInterrompido pelo usuario.")

    except Exception as e:
        print(f"[ERRO] {e}")

    finally:
        if device is not None and device.is_open():
            device.close()


if __name__ == "__main__":
    main()
