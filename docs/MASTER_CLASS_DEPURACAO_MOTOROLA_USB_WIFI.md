# 📱 Master Class: Depuração USB e Wi-Fi no Motorola (Android 12 a 16)
### Guia Definitivo de Conexão, Pareamento Sem Fio e Controle de Baixa Latência via ADB & scrcpy
**Ambiente:** Linux (Ubuntu/Debian/Arch) | **Dispositivos:** Motorola Edge / Moto G / Razr / ThinkPhone

---

## 🏛️ 1. Visão Geral da Arquitetura ADB

O Android Debug Bridge (ADB) opera em uma arquitetura cliente-servidor distribuída composta por 3 camadas:
1. **Client (Host Linux):** O comando CLI (`adb`), ferramentas como `scrcpy` ou scripts Python.
2. **Server (Host Linux - Porta 5037):** Processo em background que gerencia a multiplexação dos pacotes USB e TCP/IP.
3. **Daemon (`adbd` no Motorola):** Processo de background no sistema operacional Android que executa os comandos locais.

```mermaid
flowchart LR
    subgraph PC_LINUX["Host Linux (Desenvolvedor)"]
        CLI["ADB Client / Python Bridge"]
        SVR["ADB Server (Porta 5037)"]
        SCR["scrcpy (Espelhamento 60fps)"]
        CLI --> SVR
        SCR --> SVR
    end

    subgraph PROTOCOLO["Camada de Transporte"]
        USB["Cabo USB-C (Vendor: 22b8)"]
        WIFI["Wi-Fi Local (TLS Pair / TCP 5555)"]
    end

    subgraph MOTOROLA["Smartphone Motorola"]
        ADBD["adbd (Daemon de Sistema)"]
        SHELL["Android OS / Shell"]
        ADBD --> SHELL
    end

    SVR -- "USB" --> USB --> ADBD
    SVR -- "TCP/IP" --> WIFI --> ADBD
```

---

## ⚙️ 2. Ativação dos Menus no Motorola (Pré-requisitos no Aparelho)

### Passo 1: Desbloquear as "Opções do Desenvolvedor"
1. Abra **Configurações** (`Settings`) no Motorola.
2. Role até o final e toque em **Sobre o telefone** (`About phone`).
3. Localize o campo **Número da versão** (`Build number`).
4. Toque repetidamente **7 vezes** sobre ele até aparecer a mensagem *"Você agora é um desenvolvedor!"*.
5. Digite o PIN ou padrão de desbloqueio da tela se solicitado.

### Passo 2: Ativar a Depuração USB
1. Volte para **Configurações** -> **Sistema** -> **Opções do desenvolvedor**.
2. Role até a seção *Depuração* e ative o botão **Depuração USB** (`USB debugging`).
3. Toque em **OK** no diálogo de confirmação.

---

## 🔌 3. Depuração via Cabo USB

### Passo a Passo:
1. Conecte o cabo USB-C do computador à porta do Motorola.
2. Quando a notificação USB surgir na barra de status, selecione o modo **Transferência de arquivos / Android Auto** ou **Somente carga**.
3. Na tela do aparelho aparecerá o pop-up de segurança com a chave RSA:
   > *"Permitir depuração USB? A impressão digital da chave RSA do computador é: XX:XX:..."*
4. Marque a opção **"Sempre permitir a partir deste computador"** e toque em **Permitir**.

### Validação no Terminal Linux:
```bash
adb devices -l
```
*Saída esperada:*
```text
List of devices attached
ZY22H8L9XQ             device usb:3-2 product:edge60neo model:motorola_edge_60_neo device:dubai
```
Se o status exibir `unauthorized`, destrave a tela do Motorola e confirme o diálogo RSA.

---

## 📶 4. Depuração via Wi-Fi (Sem Cabos)

Existem dois métodos para conexão sem fio no ecossistema Android:

### Método A: Depuração por Wi-Fi Nativa (Android 11+ via TLS - 100% Sem Fio)
*Não requer conectar o cabo em momento algum.*

1. Conecte o PC e o Motorola na **mesma rede Wi-Fi** (ex: 5 GHz para menor latência).
2. No Motorola, acesse: **Configurações** -> **Sistema** -> **Opções do desenvolvedor** -> toque no texto **Depuração por Wi-Fi** (não apenas no toggle).
3. Ative o toggle **Depuração por Wi-Fi**.
4. Toque em **"Parear dispositivo com código de pareamento"**.
5. Uma janela exibirá:
   - **Endereço IP e porta de pareamento** (ex: `192.168.0.71:39485`)
   - **Código de pareamento Wi-Fi** de 6 dígitos (ex: `849201`)
6. No terminal do Linux, execute o pareamento:
   ```bash
   adb pair 192.168.0.71:39485 849201
   ```
   *Resposta esperada:* `Successfully paired to 192.168.0.71:39485 [guid=adb-...]`
7. Agora, olhe na tela anterior do celular (abaixo de *Endereço IP e porta*) a **porta de conexão** (que é diferente da porta de pareamento, ex: `41229`).
8. Execute a conexão final:
   ```bash
   adb connect 192.168.0.71:41229
   ```
   *Resposta esperada:* `connected to 192.168.0.71:41229`

---

### Método B: Modo TCP/IP Clássico (Porta Fixa 5555)
*Ideal se você puder plugar o cabo uma vez para fixar a porta 5555.*

1. Conecte o cabo USB no Motorola e verifique se aparece em `adb devices`.
2. Habilite a escuta TCP/IP na porta 5555:
   ```bash
   adb tcpip 5555
   ```
3. Desconecte o cabo USB do Motorola.
4. Descubra o IP do Motorola (em *Configurações -> Sobre o telefone -> Status -> Endereço IP*).
5. Conecte via Wi-Fi:
   ```bash
   adb connect 192.168.0.71:5555
   ```
6. Pronto! Agora o dispositivo responderá sem cabos mesmo após reiniciar terminais.

---

## 🖥️ 5. Espelhamento de Tela de Baixa Latência (`scrcpy`)

Com o ADB conectado (seja por USB ou Wi-Fi), você pode espelhar e controlar o celular na tela do Linux com 60 FPS e latência inferior a 15ms:

```bash
# 1. Espelhamento padrão ultrarrápido com tela física desligada (poupa bateria):
scrcpy --stay-awake --turn-screen-off --max-fps 60

# 2. Espelhamento em rede Wi-Fi com limitação de bitrate para evitar jitter:
scrcpy -b 8M --max-size 1600 --max-fps 60 --turn-screen-off

# 3. Encaminhamento de áudio com baixa latência:
scrcpy --audio-codec=opus --audio-buffer=40
```

---

## 🐍 6. Automação com Python no Sovereign AI Hub

Utilize a ferramenta desenvolvida para o Hub em [`scripts/masterclass_motorola_adb_bridge.py`](file:///home/doido/05_meu_hub_privado/ai-engineer-skills-hub/scripts/masterclass_motorola_adb_bridge.py):

```bash
# Varredura de status, bateria, temperatura e UDEV:
python3 /home/doido/05_meu_hub_privado/ai-engineer-skills-hub/scripts/masterclass_motorola_adb_bridge.py --scan

# Chavear porta TCP/IP 5555 automaticamente:
python3 /home/doido/05_meu_hub_privado/ai-engineer-skills-hub/scripts/masterclass_motorola_adb_bridge.py tcpip 5555

# Conectar via IP Wi-Fi:
python3 /home/doido/05_meu_hub_privado/ai-engineer-skills-hub/scripts/masterclass_motorola_adb_bridge.py connect 192.168.0.71 5555

# Parear com código TLS:
python3 /home/doido/05_meu_hub_privado/ai-engineer-skills-hub/scripts/masterclass_motorola_adb_bridge.py pair 192.168.0.71 <PORTA_PAIR> <CODIGO>
```

---

## 🛡️ 7. Tabela de Resolução de Problemas (Troubleshooting)

| Sintoma | Causa Raiz | Solução Determinística |
| :--- | :--- | :--- |
| `no permissions (udev)` | Falta de regra UDEV para o Vendor Motorola (`22b8`) | Execute: `sudo bash -c 'echo "ATTR{idVendor}==\"22b8\", MODE=\"0666\", GROUP=\"plugdev\"" > /etc/udev/rules.d/51-android.rules && udevadm control --reload-rules'` |
| `device unauthorized` | Chave RSA não aceita na tela | Destrave o celular, marque *"Sempre permitir"* e toque em OK. |
| `cannot connect: Connection refused` | Daemon Wi-Fi desligou ou IP mudou | Reative o toggle "Depuração por Wi-Fi" ou rode `adb tcpip 5555` via USB. |
| `failed to authenticate` | Código de pareamento expirou (30s) | Gere um novo código no celular e rode `adb pair` imediatamente. |
| `device offline` | Servidor ADB do Linux dessincronizado | Execute: `adb kill-server && adb start-server` |
