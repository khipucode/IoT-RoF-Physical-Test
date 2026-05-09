#!/usr/bin/env python3
"""
receiver_coordinator.py - Receptor no Coordinator para testes de PDR.

Escuta pacotes enviados pelo Router, salva log em CSV e exibe resumo de PDR
ao encerrar (Ctrl+C). Os dados sao gravados incrementalmente no CSV para
evitar perda em caso de interrupcao.

Uso:
    python3 tests/receiver_coordinator.py
    python3 tests/receiver_coordinator.py --output-csv logs/exp01_receiver.csv --expected 1000
"""

import sys
import os
import time
import argparse
import csv
import json

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from config.xbee_config import COORDINATOR_PORT, BAUD_RATE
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


def parse_packet(raw: str) -> dict:
    parts = {}
    for token in raw.split(';'):
        token = token.strip()
        if '=' in token:
            k, v = token.split('=', 1)
            parts[k.strip()] = v.strip()
    return parts


def main():
    defaults = load_defaults()

    parser = argparse.ArgumentParser(
        description="Receptor no Coordinator (/dev/ttyUSB0) para testes de PDR."
    )
    parser.add_argument(
        '--output-csv', type=str,
        default=defaults.get('receiver_csv', 'logs/receiver_log.csv'),
        metavar='PATH',
        help='Arquivo CSV de saida (padrao: logs/receiver_log.csv)'
    )
    parser.add_argument(
        '--expected', type=int,
        default=defaults.get('num_packets', 0),
        metavar='N',
        help='Numero esperado de pacotes para calculo de PDR ao final'
    )

    args = parser.parse_args()

    os.makedirs(_LOGS_DIR, exist_ok=True)

    csv_path = args.output_csv
    if not os.path.isabs(csv_path):
        csv_path = os.path.join(_ROOT_DIR, csv_path)

    received = []

    device = XBeeDevice(COORDINATOR_PORT, BAUD_RATE)

    try:
        print(f"Abrindo Coordinator em {COORDINATOR_PORT}...")
        device.open()
        print(f"Endereco local: {device.get_64bit_addr()}")
        print(f"Salvando CSV em: {csv_path}")

        csvfile = open(csv_path, 'w', newline='')
        writer = csv.DictWriter(csvfile, fieldnames=[
            'arrival_time', 'source_address', 'seq', 'payload_size', 'raw_payload'
        ])
        writer.writeheader()
        csvfile.flush()

        def on_data_received(xbee_message):
            arrival_time = time.time()
            source_addr = str(xbee_message.remote_device.get_64bit_addr())
            raw_bytes = xbee_message.data
            raw_str = raw_bytes.decode('utf-8', errors='replace')
            payload_size = len(raw_bytes)

            parsed = parse_packet(raw_str)
            seq_str = parsed.get('SEQ', '')

            try:
                seq = int(seq_str)
            except ValueError:
                seq = -1

            row = {
                'arrival_time': f"{arrival_time:.6f}",
                'source_address': source_addr,
                'seq': seq,
                'payload_size': payload_size,
                'raw_payload': raw_str[:100],
            }

            writer.writerow(row)
            csvfile.flush()
            received.append(seq)

            print(f"[PKT] SEQ={seq:06d} | De={source_addr} | {payload_size}B | t={arrival_time:.3f}")

        device.add_data_received_callback(on_data_received)

        print(f"\nEscutando pacotes... (Ctrl+C para parar e ver resumo)\n")

        while True:
            time.sleep(0.1)

    except KeyboardInterrupt:
        print("\nReceptor encerrado pelo usuario.")

    except Exception as e:
        print(f"[ERRO] {e}")

    finally:
        if device is not None and device.is_open():
            device.close()
            print("Porta fechada.")

        try:
            csvfile.close()
        except Exception:
            pass

        valid_seqs = [s for s in received if s >= 0]
        total_received = len(set(valid_seqs))

        print(f"\nLog salvo: {csv_path} ({len(received)} pacotes capturados)")

        if valid_seqs:
            if args.expected > 0:
                total_expected = args.expected
            else:
                total_expected = max(valid_seqs)
                print(f"[INFO] --expected nao informado. Usando MAX(SEQ) = {total_expected}")

            total_lost = max(0, total_expected - total_received)
            pdr = (total_received / total_expected * 100) if total_expected > 0 else 0.0

            print(f"\n=== Resumo PDR ===")
            print(f"Pacotes esperados:  {total_expected}")
            print(f"Pacotes recebidos:  {total_received}")
            print(f"Pacotes perdidos:   {total_lost}")
            print(f"PDR:                {pdr:.2f} %")
        else:
            print("[AVISO] Nenhum pacote valido recebido.")


if __name__ == "__main__":
    main()
