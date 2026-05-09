#!/usr/bin/env python3
"""
sender_router.py - Envia pacotes PDR do Router para o Coordinator.

Usa descoberta automatica de nos para localizar o Coordinator, evitando
o problema de falha no envio por endereco fixo observado anteriormente.

Uso:
    python3 tests/sender_router.py
    python3 tests/sender_router.py --slot-time-ms 50 --payload-size 80 --num-packets 2000
    python3 tests/sender_router.py --tx-power 4 --experiment-name rof_exp_01

Formato de cada pacote enviado:
    NODE=ROUTER;SEQ=000001;TS=1710000000.123456;SIZE=0050;DATA=XXXXXXXXXX...
"""

import sys
import os
import time
import argparse
import csv
import json

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from config.xbee_config import (
    ROUTER_PORT, BAUD_RATE,
    COORDINATOR_ADDR, COORDINATOR_NI,
    XBEE_MAX_PAYLOAD_BYTES,
)
from config.utils import set_param_safe, discover_remote
from digi.xbee.devices import XBeeDevice

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
_ROOT_DIR = os.path.join(_SCRIPT_DIR, '..')
_CONFIG_FILE = os.path.join(_ROOT_DIR, 'config', 'experiment_config.json')
_LOGS_DIR = os.path.join(_ROOT_DIR, 'logs')


def load_defaults():
    try:
        with open(_CONFIG_FILE, 'r') as f:
            return json.load(f)
    except Exception:
        return {}


def build_packet(seq: int, payload_size: int) -> bytes:
    ts = time.time()
    header = f"NODE=ROUTER;SEQ={seq:06d};TS={ts:.6f};SIZE={payload_size:04d};"
    prefix = header + "DATA="
    if len(prefix) < payload_size:
        packet_str = prefix + "X" * (payload_size - len(prefix))
    else:
        packet_str = prefix
    return packet_str.encode('utf-8')


def run_sender(args):
    slot_time_s = args.slot_time_ms / 1000.0

    if args.payload_size > XBEE_MAX_PAYLOAD_BYTES:
        print(f"[AVISO] payload_size ({args.payload_size} bytes) excede o maximo recomendado "
              f"({XBEE_MAX_PAYLOAD_BYTES} bytes). O modulo pode rejeitar pacotes muito grandes.")

    os.makedirs(_LOGS_DIR, exist_ok=True)

    csv_path = args.output_csv
    if not os.path.isabs(csv_path):
        csv_path = os.path.join(_ROOT_DIR, csv_path)

    device = XBeeDevice(ROUTER_PORT, BAUD_RATE)

    try:
        print(f"Abrindo Router em {ROUTER_PORT}...")
        device.open()
        print(f"Endereco local: {device.get_64bit_addr()}")

        if args.tx_power is not None:
            ok = set_param_safe(
                device, "PL", bytearray([args.tx_power]),
                f"-> nivel {args.tx_power}"
            )
            if ok:
                device.apply_changes()
            else:
                print("[AVISO] O parametro PL nao esta disponivel neste firmware. Continuando sem alterar potencia.")

        print()
        remote_coordinator = discover_remote(device, COORDINATOR_ADDR, COORDINATOR_NI)

        if remote_coordinator is None:
            print("[ERRO] Coordinator nao encontrado na rede. Abortando.")
            return

        print(f"\nCoordinator localizado: {remote_coordinator.get_64bit_addr()}")
        print(f"\n--- Configuracao do experimento ---")
        print(f"  Nome:          {args.experiment_name}")
        print(f"  Pacotes:       {args.num_packets}")
        print(f"  Payload:       {args.payload_size} bytes")
        print(f"  Intervalo:     {args.slot_time_ms} ms")
        print(f"  Potencia TX:   {'PL=' + str(args.tx_power) if args.tx_power is not None else 'sem alteracao'}")
        print(f"  Log CSV:       {csv_path}")
        print()
        print("Iniciando em 3 segundos... (Ctrl+C para cancelar)")
        time.sleep(3)

        sent_ok = 0
        sent_fail = 0

        with open(csv_path, 'w', newline='') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(['sent_time', 'seq', 'payload_size_bytes', 'status'])
            csvfile.flush()

            for seq in range(1, args.num_packets + 1):
                packet = build_packet(seq, args.payload_size)
                sent_time = time.time()

                try:
                    device.send_data(remote_coordinator, packet)
                    status = "ok"
                    sent_ok += 1
                    print(f"[{seq:06d}/{args.num_packets}] OK  ({len(packet)} bytes)")
                except Exception as e:
                    status = f"fail"
                    sent_fail += 1
                    print(f"[{seq:06d}/{args.num_packets}] FALHA: {e}")

                writer.writerow([f"{sent_time:.6f}", seq, len(packet), status])
                csvfile.flush()

                if seq < args.num_packets:
                    time.sleep(slot_time_s)

        print(f"\n=== Transmissao concluida ===")
        print(f"Enviados com sucesso: {sent_ok}")
        print(f"Falhas:              {sent_fail}")
        print(f"Total:               {args.num_packets}")
        print(f"Log: {csv_path}")

    except KeyboardInterrupt:
        print("\nTransmissao interrompida pelo usuario.")

    except Exception as e:
        print(f"[ERRO] {e}")

    finally:
        if device is not None and device.is_open():
            device.close()
            print("Porta fechada.")


def main():
    defaults = load_defaults()

    parser = argparse.ArgumentParser(
        description="Envia pacotes PDR do Router (/dev/ttyUSB1) para o Coordinator."
    )
    parser.add_argument(
        '--slot-time-ms', type=int,
        default=defaults.get('slot_time_ms', 100),
        metavar='MS',
        help='Intervalo entre pacotes em milissegundos (padrao: 100)'
    )
    parser.add_argument(
        '--payload-size', type=int,
        default=defaults.get('payload_size_bytes', 50),
        metavar='BYTES',
        help='Tamanho do payload em bytes (padrao: 50)'
    )
    parser.add_argument(
        '--num-packets', type=int,
        default=defaults.get('num_packets', 1000),
        metavar='N',
        help='Numero total de pacotes a enviar (padrao: 1000)'
    )
    parser.add_argument(
        '--tx-power', type=int,
        default=defaults.get('tx_power_level'),
        metavar='LEVEL',
        choices=[0, 1, 2, 3, 4],
        help='Potencia TX: 0=-10dBm, 1=-6dBm, 2=-4dBm, 3=-2dBm, 4=0dBm (padrao: sem alteracao)'
    )
    parser.add_argument(
        '--experiment-name', type=str,
        default=defaults.get('experiment_name', 'pdr_router_to_coordinator'),
        metavar='NAME',
        help='Nome do experimento (para identificacao nos logs)'
    )
    parser.add_argument(
        '--output-csv', type=str,
        default=defaults.get('output_csv', 'logs/sender_log.csv'),
        metavar='PATH',
        help='Arquivo CSV de log do transmissor (padrao: logs/sender_log.csv)'
    )

    args = parser.parse_args()
    run_sender(args)


if __name__ == "__main__":
    main()
