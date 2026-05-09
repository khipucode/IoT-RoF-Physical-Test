# Logs

Esta pasta armazena os arquivos CSV gerados durante os experimentos de PDR.

## Arquivos gerados automaticamente

| Arquivo | Gerado por | Descricao |
|---|---|---|
| `sender_log.csv` | `tests/sender_router.py` | Log do transmissor |
| `receiver_log.csv` | `tests/receiver_coordinator.py` | Log do receptor |

## Formato do log do transmissor (`sender_log.csv`)

```
sent_time,seq,payload_size_bytes,status
1710000000.123456,1,50,ok
1710000000.224567,2,50,ok
1710000000.325678,3,50,fail
```

- `sent_time`: timestamp Unix no momento do envio
- `seq`: numero de sequencia (1 a N)
- `payload_size_bytes`: tamanho real do pacote enviado
- `status`: `ok` ou `fail`

## Formato do log do receptor (`receiver_log.csv`)

```
arrival_time,source_address,seq,payload_size,raw_payload
1710000000.134567,0013A20041839DCA,1,50,NODE=ROUTER;SEQ=000001;TS=...
1710000000.235678,0013A20041839DCA,2,50,NODE=ROUTER;SEQ=000002;TS=...
```

- `arrival_time`: timestamp Unix no momento da recepcao
- `source_address`: endereco 64-bit do transmissor
- `seq`: numero de sequencia extraido do payload
- `payload_size`: tamanho em bytes do payload recebido
- `raw_payload`: primeiros 100 caracteres do payload

## Calcular PDR a partir dos logs

```bash
python3 tools/analyze_pdr.py logs/receiver_log.csv --expected 1000
python3 tools/analyze_pdr.py logs/receiver_log.csv --expected 1000 --verbose
```
