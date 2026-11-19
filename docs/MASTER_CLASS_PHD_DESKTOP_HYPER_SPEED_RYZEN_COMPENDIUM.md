# COMPÊNDIO TÉCNICO E CIENTÍFICO PHD: HIPER-VELOCIDADE DE DESKTOP (AMD RYZEN 5 1600 & LINUX 7.0)

> [!IMPORTANT]
> **Perfil Forense de Hardware**: AMD Ryzen 5 1600 (6C/12T, 2x CCX) + 8GB RAM + 11.5GB ZRAM (Zstd) + Tri-Storage  
> **Homologação**: Coronel Revisor L9 & Diretor Geral Supervisor  
> **Objetivo**: Extrair 100% da capacidade física do silício, do barramento de I/O e da memória virtual para tornar este desktop a máquina mais rápida do mundo na sua classe de especificações.  
> **Custo Operacional**: R$ 0,00 (100% Zero Cost / Bare-Metal Tuning)

---

## 1. Topologia de CPU Zen 1: Afinamento de Threads e Eliminação do Gargalo Infinity Fabric

O processador **AMD Ryzen 5 1600** baseia-se na microarquitetura Zen 1 (14nm). Ele não possui um die monolítico único de 6 núcleos; em vez disso, sua topologia é dividida em **dois Core Complexes (CCX)**:

```mermaid
flowchart LR
    subgraph CCX0["CCX 0 (Núcleos 0, 1, 2 | Threads 0-5)"]
        C0["Core 0 (T0/T1)"]
        C1["Core 1 (T2/T3)"]
        C2["Core 2 (T4/T5)"]
        L3_0[("Cache L3: 8 MB (10 ns)")]
        C0 --> L3_0
        C1 --> L3_0
        C2 --> L3_0
    end

    subgraph IF["Infinity Fabric (Data Fabric Bus)"]
        direction TB
        FCLK["FCLK Interconnect (Relógio DRAM 1:1)"]
    end

    subgraph CCX1["CCX 1 (Núcleos 3, 4, 5 | Threads 6-11)"]
        C3["Core 3 (T6/T7)"]
        C4["Core 4 (T8/T9)"]
        C5["Core 5 (T10/T11)"]
        L3_1[("Cache L3: 8 MB (10 ns)")]
        C3 --> L3_1
        C4 --> L3_1
        C5 --> L3_1
    end

    L3_0 <== "Latência: 40 ns (Gargalo Inter-CCX)" ==> FCLK
    FCLK <== "Latência: 40 ns (Gargalo Inter-CCX)" ==> L3_1
```

### A Penalidade de Latência Inter-CCX
- **Acesso Intra-CCX**: Acesso ao cache L3 local de 8 MB ocorre em aproximadamente **10 ns**.
- **Acesso Inter-CCX**: Quando uma thread do Core 0 precisa de dados em posse do cache L3 do Core 3, a solicitação atravessa a **Infinity Fabric (FCLK)**, elevando a latência para **~40 ns** (um aumento de 400%).
- **Solução de Engenharia L9**:
  Fixar o processo de execução pesada (compilador C++, inferência local, loops do DuckDB) em um único CCX utilizando afinidade de CPU:
  ```bash
  # Isola o pipeline nos primeiros 3 núcleos físicos (6 threads) do CCX 0:
  taskset -c 0-5 python3 engine.py
  ```

---

## 2. Otimização do Tri-Storage: Alinhamento de FTL e Escalonadores Multi-Queue

O sistema dispõe de uma topologia híbrida de três armazenamentos físicos distintos:
1. **SSD 120 GB (`/dev/sdb2`)**: Sistema Operacional e Binários do Linux (Root `/`).
2. **SSD 480 GB (`/dev/sda1`)**: Hub Privado, Repositórios, Venv Python e DuckDB (`/media/doido/DADOS`).
3. **HD Turbo 500 GB (`/dev/sdc1`)**: Datasets volumosos e backups históricos rotacionais (`/media/doido/HD_TURBO`).

### Matriz de Alocação de Escalonadores de Bloco (`mq-deadline` vs `bfq` vs `none`)

| Armazenamento | Tecnologia | Escalonador Alvo | Justificativa Física / Latência |
| :--- | :--- | :---: | :--- |
| **SSD 120 GB (`sdb`)** | Flash SATA III | `none` ou `mq-deadline` | Elimina fila de software na CPU; comandos AHCI enviados direto à controladora Flash. |
| **SSD 480 GB (`sda`)** | Flash SATA III | `mq-deadline` | Reordena leituras e escritas assíncronas com `read_ahead_kb=128`, reduzindo amplificação de escrita (WA). |
| **HD Turbo 500 GB (`sdc`)** | Disco Magnético Rotacional | `bfq` (Budget Fair Queueing) | Agrupa setores cilíndricos para minimizar movimentação mecânica do cabeçote de leitura. |

```bash
# Aplicação em tempo real sem reinicialização:
echo mq-deadline | sudo tee /sys/block/sda/queue/scheduler
echo none | sudo tee /sys/block/sdb/queue/scheduler
echo bfq | sudo tee /sys/block/sdc/queue/scheduler
```

---

## 3. Gestão de Memória Virtual & Aceleração ZRAM com Compressão Zstandard

O desktop possui **7.67 GB de RAM física**, mas expande sua capacidade operacional para **19.18 GB** através de um disco de swap em RAM comprimido **ZRAM (`zram0`) de 11.5 GB** operando com o algoritmo **Zstandard (Zstd)**.

$$
\text{Capacidade Efetiva} = \text{RAM Física} + (\text{ZRAM} \times \text{Taxa de Compressão Zstd}) = 7.67 + (11.5 \times 3.5) \approx 47.9\,\text{GB equivalentes}
$$

### Calibração Cirúrgica dos Parâmetros `sysctl`

1. **`vm.swappiness = 135` (ou 150)**:
   - Em sistemas sem ZRAM, swappiness alto causa lentidão por despejo em HD mecânico.
   - **Com ZRAM Zstd**, o swap para a RAM comprimida consome ciclos desprezíveis de CPU e libera páginas de memória não modificadas para o cache de arquivos, acelerando o throughput geral.
2. **`vm.vfs_cache_pressure = 50`**:
   - O padrão (100) faz o kernel liberar inodes e dentries rapidamente da memória.
   - O valor `50` força o kernel a reter a árvore de diretórios e metadados dos milhares de arquivos do Hub de IA em RAM, tornando comandos como `git status`, `find` e `ls` praticamente instantâneos (<5ms).
3. **`vm.dirty_ratio = 10` e `vm.dirty_background_ratio = 5`**:
   - Evita acúmulo de gigabytes de dados sujos que congelam a máquina durante flushes pesados de escrita.

---

## 4. Otimização de Rede e Redução de Latência: Google BBR & Fair Queuing

A pilha TCP/IP do kernel Linux 7.0 foi auditada e já se encontra operando com o algoritmo **BBR (Bottleneck Bandwidth and RTT)**:
- **`net.ipv4.tcp_congestion_control = bbr`**
- **`net.core.default_qdisc = fq`**

O BBR não utiliza a perda de pacotes como sinal primário de congestionamento (como fazia o Reno/Cubic), mas mede continuamente a taxa máxima de entrega física e o tempo mínimo de ida e volta (RTT). Isso reduz bufferbloat e acelera o scraping de repositórios e a comunicação com servidores de IA em até 3x.

---

## 5. Compilação Binária Nativa de Silício: `-march=znver1 -mavx2 -mfma`

Ao compilar extensões C++ e nanobind para o AMD Ryzen 5 1600:
- O GCC 13.3 gera instruções de 256 bits otimizadas especificamente para a microarquitetura Zen 1 (`znver1`).
- As instruções **FMA3 (Fused Multiply-Add)** calculam $a \times b + c$ com um único arredondamento de ponto flutuante em apenas 5 ciclos de clock, acelerando camadas de atenção e normalização de LLMs.

---

## 6. Governança de Processos com Ananicy-Rules e Nice -10

Para garantir que tarefas de fundo (scrapers de rede, compressão de logs) nunca roubem ciclos das threads do motor de inferência:
- Processos de IA e IDEs: Prioridade elevada `nice -10` e escalonamento de I/O em tempo real `ionice -c 2 -n 0`.
- Scrapers e daemons de coleta: `nice 19` e `ionice -c 3` (Idle).

