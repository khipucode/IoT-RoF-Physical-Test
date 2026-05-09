# XBee PDR Tests — Radio-over-Fiber IoT

Scripts Python para testes de PDR (Packet Delivery Ratio) com modulos XBee Pro S2C
em enlace ponto a ponto, voltados para experimentos de IoT sobre Radio-over-Fiber (RoF).

---

## Configuracao do sistema

| Item | Valor |
|---|---|
| Coordinator | `/dev/ttyUSB0` |
| Router | `/dev/ttyUSB1` |
| Baud rate | `57600 bps` |
| API mode | `AP = 1` |
| PAN ID | `1234` |
| Canal | `CH = 0C` |
| Coordinator addr | `0013A20041839DB1` |
| Router addr | `0013A20041839DCA` |

Para alterar qualquer um desses valores, edite `config/xbee_config.py`.

---

## Estrutura de arquivos

```
xbee_pdr_tests/
├── config/
│   ├── xbee_config.py           # Constantes: portas, enderecos, parametros
│   ├── utils.py                  # Funcoes auxiliares compartilhadas
│   └── experiment_config.json   # Parametros padrao dos experimentos
├── tools/
│   ├── check_network.py          # Verifica AI, CH, ID, DH/DL dos dois modulos
│   ├── discover_nodes.py         # Descobre nos a partir do Coordinator
│   ├── configure_coordinator.py  # Configura CE, AP, ID, SC, BD, NI
│   ├── configure_router.py       # Configura CE, AP, ID, SC, BD, SM, NI
│   ├── configure_destinations.py # Configura DH/DL entre os dois modulos
│   ├── diagnose_coordinator.py   # Le todos os parametros AT do Coordinator
│   ├── diagnose_router.py        # Le todos os parametros AT do Router
│   ├── force_channel.py          # Forca CH = 0C nos dois modulos
│   ├── reset_xbees.py            # Reinicia os dois modulos via FR
│   └── analyze_pdr.py            # Calcula PDR a partir do CSV do receptor
├── tests/
│   ├── receiver_coordinator.py   # Receptor PDR no Coordinator, salva CSV
│   ├── sender_router.py          # Transmissor PDR: Router -> Coordinator
│   ├── receiver_router.py        # Receptor simples no Router
│   ├── sender_coordinator.py     # Transmissor: Coordinator -> Router
│   ├── broadcast_test.py         # Broadcast a partir do Coordinator
│   ├── test_router_to_coordinator.py  # Teste funcional: 5 pacotes Router -> Coordinator
│   └── test_coordinator_to_router.py # Teste funcional: 5 pacotes Coordinator -> Router
└── logs/
    └── (arquivos CSV gerados pelos experimentos)
```

---

## Pre-requisitos

```bash
pip install digi-xbee
```

---

## Ordem recomendada de uso

### 1. Verificar estado dos modulos

```bash
python3 tools/diagnose_coordinator.py
python3 tools/diagnose_router.py
```

### 2. Verificar estado da rede

```bash
python3 tools/check_network.py
```

Parametros esperados: `AI = 00`, `CH = 0C`, `ID = 1234`.

Se CH estiver diferente entre os modulos, execute:

```bash
python3 tools/force_channel.py
```

### 3. Descobrir nos

```bash
python3 tools/discover_nodes.py
```

Resultado esperado:
```
No encontrado: 0013A20041839DCA | NI=ROUTER
```

### 4. Teste funcional rapido

Abra dois terminais:

**Terminal 1 — receptor no Coordinator:**
```bash
python3 tests/receiver_coordinator.py
```

**Terminal 2 — transmissor no Router (5 pacotes):**
```bash
python3 tests/test_router_to_coordinator.py
```

Ou no sentido inverso:

**Terminal 1:**
```bash
python3 tests/receiver_router.py
```

**Terminal 2:**
```bash
python3 tests/test_coordinator_to_router.py
```

---

## Experimento de PDR completo (Router -> Coordinator)

### Passo 1 — Iniciar receptor no Coordinator

```bash
python3 tests/receiver_coordinator.py --output-csv logs/receiver_log.csv --expected 1000
```

### Passo 2 — Iniciar transmissor no Router

```bash
python3 tests/sender_router.py --slot-time-ms 100 --payload-size 50 --num-packets 1000
```

Aguarde o transmissor terminar (ou pressione Ctrl+C no receptor apos o termino).

### Passo 3 — Calcular PDR

```bash
python3 tools/analyze_pdr.py logs/receiver_log.csv --expected 1000
```

Saida esperada:
```
=== Resultado PDR ===
Arquivo:            logs/receiver_log.csv
Linhas no CSV:      973
Pacotes esperados:  1000
Pacotes recebidos:  973
Pacotes perdidos:   27
PDR:                97.30 %
```

Para listar as sequencias perdidas:
```bash
python3 tools/analyze_pdr.py logs/receiver_log.csv --expected 1000 --verbose
```

---

## Parametros configuracoes

### Via linha de comando

```bash
python3 tests/sender_router.py \
  --slot-time-ms 50 \
  --payload-size 80 \
  --num-packets 2000 \
  --tx-power 4 \
  --experiment-name rof_exp_01 \
  --output-csv logs/rof_exp_01_sender.csv
```

| Parametro | Descricao | Padrao |
|---|---|---|
| `--slot-time-ms` | Intervalo entre pacotes (ms) | `100` |
| `--payload-size` | Tamanho total do payload em bytes | `50` |
| `--num-packets` | Numero total de pacotes | `1000` |
| `--tx-power` | Nivel de potencia TX (0-4, parametro PL do XBee) | sem alteracao |
| `--experiment-name` | Nome do experimento (identificacao no log) | do JSON |
| `--output-csv` | Caminho do arquivo CSV do transmissor | `logs/sender_log.csv` |

### Via arquivo JSON

Edite `config/experiment_config.json`:

```json
{
    "slot_time_ms": 100,
    "payload_size_bytes": 50,
    "num_packets": 1000,
    "tx_power_level": null,
    "experiment_name": "test_pdr_router_to_coordinator",
    "output_csv": "logs/sender_log.csv",
    "receiver_csv": "logs/receiver_log.csv"
}
```

Os valores do JSON sao usados como padrao. Argumentos da linha de comando
sobrescrevem os valores do JSON.

---

## Potencia de transmissao (parametro PL)

| PL | Potencia |
|---|---|
| 0 | -10 dBm |
| 1 | -6 dBm |
| 2 | -4 dBm |
| 3 | -2 dBm |
| 4 | 0 dBm (maximo, padrao de fabrica) |

Se o firmware nao suportar `PL`, o script exibe um aviso e continua sem alterar a potencia:

```
[AVISO] PL -> nivel 2 nao disponivel: Invalid command
[AVISO] O parametro PL nao esta disponivel neste firmware. Continuando sem alterar potencia.
```

---

## Formato dos pacotes enviados pelo sender_router.py

```
NODE=ROUTER;SEQ=000001;TS=1710000000.123456;SIZE=0050;DATA=XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
```

| Campo | Descricao |
|---|---|
| `NODE` | Identificacao do no transmissor |
| `SEQ` | Numero de sequencia incremental (6 digitos) |
| `TS` | Timestamp Unix com 6 casas decimais |
| `SIZE` | Tamanho configurado do payload |
| `DATA` | Preenchimento com 'X' para atingir o tamanho desejado |

O campo `SEQ` e usado pelo receptor para calcular PDR.

---

## Diagnostico e recuperacao

### Modulos nao se comunicam

```bash
python3 tools/check_network.py
```

Se `AI != 00` ou `CH` diferente entre os modulos:

```bash
python3 tools/force_channel.py
python3 tools/reset_xbees.py
python3 tools/check_network.py
```

### Reconfigurar do zero

```bash
python3 tools/configure_coordinator.py
python3 tools/configure_router.py
python3 tools/configure_destinations.py
```

### Verificar descuberta de nos

```bash
python3 tools/discover_nodes.py
```

---

## Observacoes sobre o firmware (VR = 2003)

- `JV`, `OP`, `OI` **nao sao suportados** neste firmware. Os scripts tratam isso
  automaticamente com aviso, sem interromper a execucao.
- O envio unicast por **endereco fixo** pode apresentar falha de transmissao.
  Todos os scripts de envio usam **descoberta automatica de nos** via `discover_remote()`
  em `config/utils.py`, que foi o metodo confirmado como funcional.
- O campo `NI` do Router era originalmente "Sink 2". Apos `configure_router.py`,
  foi alterado para "ROUTER". Se o NI for diferente, a descoberta ainda funciona
  pelo endereco 64-bit.

---

## Scripts originais (pasta pai)

Os scripts originais em `../` foram mantidos intactos como referencia historica.
Esta pasta (`xbee_pdr_tests/`) contem versoes reorganizadas e expandidas.
