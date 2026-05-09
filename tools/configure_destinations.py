#!/usr/bin/env python3
"""
configure_destinations.py - Configura DH/DL entre Coordinator e Router.

Coordinator -> DH/DL apontam para o Router.
Router      -> DH/DL apontam para o Coordinator.

Uso:
    python3 tools/configure_destinations.py
"""

import sys
import os
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from config.xbee_config import COORDINATOR_PORT, ROUTER_PORT, BAUD_RATE
from digi.xbee.devices import XBeeDevice


def get_address(device):
    sh = device.get_parameter("SH")
    sl = device.get_parameter("SL")
    return sh, sl


def addr_str(sh, sl):
    return sh.hex().upper() + sl.hex().upper()


def main():
    coordinator = XBeeDevice(COORDINATOR_PORT, BAUD_RATE)
    router = XBeeDevice(ROUTER_PORT, BAUD_RATE)

    try:
        print("Abrindo Coordinator...")
        coordinator.open()

        print("Abrindo Router...")
        router.open()

        coord_sh, coord_sl = get_address(coordinator)
        router_sh, router_sl = get_address(router)

        print(f"\nCoordinator: {addr_str(coord_sh, coord_sl)}")
        print(f"Router:      {addr_str(router_sh, router_sl)}")

        print("\nConfigurando destinos...")

        coordinator.set_parameter("DH", router_sh)
        coordinator.set_parameter("DL", router_sl)

        router.set_parameter("DH", coord_sh)
        router.set_parameter("DL", coord_sl)

        coordinator.write_changes()
        router.write_changes()
        coordinator.apply_changes()
        router.apply_changes()

        time.sleep(1)

        dh_c = coordinator.get_parameter("DH").hex().upper()
        dl_c = coordinator.get_parameter("DL").hex().upper()
        dh_r = router.get_parameter("DH").hex().upper()
        dl_r = router.get_parameter("DL").hex().upper()

        print(f"\nVerificacao final:")
        print(f"  Coordinator DH/DL: {dh_c} / {dl_c}")
        print(f"  Router DH/DL:      {dh_r} / {dl_r}")

        print("\n[OK] Destinos configurados.")

    except Exception as e:
        print(f"[ERRO] {e}")

    finally:
        if coordinator is not None and coordinator.is_open():
            coordinator.close()
        if router is not None and router.is_open():
            router.close()


if __name__ == "__main__":
    main()
