#!/usr/bin/env python3
"""
analyze_pdr.py - Calcula PDR a partir do CSV gerado pelo receiver_coordinator.py.

Uso:
    python3 tools/analyze_pdr.py logs/receiver_log.csv --expected 1000
    python3 tools/analyze_pdr.py logs/receiver_log.csv --expected 1000 --verbose
"""

import sys
import os
import csv
import argparse


def main():
    parser = argparse.ArgumentParser(
        description="Calcula PDR a partir do CSV do receptor."
    )
    parser.add_argument(
        'csv_file',
        metavar='CSV_FILE',
        help='Arquivo CSV gerado pelo receiver_coordinator.py'
    )
    parser.add_argument(
        '--expected',
        type=int,
        default=0,
        metavar='N',
        help='Numero de pacotes enviados (se omitido, usa MAX(SEQ))'
    )
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Lista as sequencias perdidas'
    )

    args = parser.parse_args()

    if not os.path.isfile(args.csv_file):
        print(f"[ERRO] Arquivo nao encontrado: {args.csv_file}")
        sys.exit(1)

    received_seqs = []
    total_rows = 0

    with open(args.csv_file, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            total_rows += 1
            try:
                seq = int(row['seq'])
                if seq >= 0:
                    received_seqs.append(seq)
            except (ValueError, KeyError):
                pass

    if not received_seqs:
        print("[AVISO] Nenhum pacote valido encontrado no CSV.")
        sys.exit(0)

    unique_seqs = list(set(received_seqs))
    total_received = len(unique_seqs)
    max_seq = max(unique_seqs)

    if args.expected > 0:
        total_expected = args.expected
    else:
        total_expected = max_seq
        print(f"[INFO] --expected nao informado. Usando MAX(SEQ) = {total_expected}")

    total_lost = max(0, total_expected - total_received)
    pdr = (total_received / total_expected * 100) if total_expected > 0 else 0.0

    print(f"\n=== Resultado PDR ===")
    print(f"Arquivo:            {args.csv_file}")
    print(f"Linhas no CSV:      {total_rows}")
    print(f"Pacotes esperados:  {total_expected}")
    print(f"Pacotes recebidos:  {total_received}")
    print(f"Pacotes perdidos:   {total_lost}")
    print(f"PDR:                {pdr:.2f} %")

    if args.verbose and total_lost > 0:
        received_set = set(unique_seqs)
        missing = [s for s in range(1, total_expected + 1) if s not in received_set]
        print(f"\nSequencias perdidas ({len(missing)}):")
        for s in missing[:100]:
            print(f"  SEQ={s:06d}")
        if len(missing) > 100:
            print(f"  ... e mais {len(missing) - 100} pacotes.")


if __name__ == "__main__":
    main()
