# Teste da nuvem

Data (UTC): 2026-12-31. Branch: `claude/teste-nuvem`, criada da `main` em `c135a3a`.

## 1. `python3 tests/release.py`

Passou (código de saída 0, cerca de 5 s). Resultado final:

```
OK: perfis principais e laboratório reproduzíveis, separação cliente/servidor e backup
```

Exportou os perfis `core`, `visual`, `fallback` e `cosmonautics` (versão 0.9.0).
Não abre o jogo nem o servidor: não comprova que o pacote roda nesta máquina.

## 2. Máquina

- Java: OpenJDK 21.0.13.1 (build 21.0.13.1+2-1-24.04.1-Ubuntu)
- Python: 3.13.18
- CPUs: 4
- Memória: 15 GiB no total, 15 GiB disponíveis, sem swap
- Disco em `/`: 252 GB de tamanho, 9,5 GB usados, 60 GB disponíveis (14% de uso)

## 3. Rede (`curl -sI --max-time 15` na raiz de cada host, via proxy do ambiente)

| Host | HTTP | Tempo |
|---|---|---|
| cdn.modrinth.com | 404 | 0,33 s |
| maven.neoforged.net | 200 | 0,76 s |
| piston-data.mojang.com | 404 | 0,59 s |
| maven.ftb.dev | 200 | 0,69 s |
| edge.forgecdn.net | 404 | 0,55 s |

Os cinco responderam; nenhum foi bloqueado pelo proxy.
O 404 veio do pedido à raiz, sem arquivo; o download de um arquivo real não foi testado.

Nenhum mod foi baixado e nada foi instalado.
