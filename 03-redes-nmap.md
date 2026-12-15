# 03 — Redes e reconhecimento

## Objetivo
Entender como dois computadores conversam (TCP/IP) e como mapear o que uma
máquina expõe na rede — primeiro passo de qualquer teste de segurança.

> Convenção: blocos de **Comando** mostram o que foi digitado; blocos de
> **Saída** mostram o que o terminal retornou.

---

## Conceitos de rede

- **IP** — endereço da máquina na rede (ex: `10.0.2.15`).
- **Porta** — identifica o serviço dentro da máquina (22=SSH, 80=HTTP,
  443=HTTPS, 53=DNS). IP + porta = **socket**.
- **Protocolo:**
  - **TCP** — confiável, confirma entrega e mantém ordem (site, SSH, email).
  - **UDP** — rápido, sem confirmação (streaming, jogos, DNS).
  - **ICMP** — controle (usado pelo `ping`); não tem porta.

### Ver o próprio endereço
**Comando:**
```bash
ip a
```
**Saída:**
```
2: eth0: <BROADCAST,MULTICAST,UP,LOWER_UP> ...
    link/ether 08:00:27:c3:fb:76 ...          # MAC address (camada 2)
    inet 10.0.2.15/24 brd 10.0.2.255 ...      # IP /24 = rede 10.0.2.x
```
O `/24` é a máscara: os 24 primeiros bits (`10.0.2`) são a rede, o último número
é o host. `brd` é o endereço de broadcast (chega a todos da rede).

### Ver portas abertas localmente
**Comando:**
```bash
ss -tlnp
```
**Saída:**
```
State   Local Address:Port
LISTEN  0.0.0.0:22          # SSH escutando em todas as placas
```
Serviço em `0.0.0.0` aceita conexões de **qualquer rede** (risco); em
`127.0.0.1`, só da própria máquina.

---

## Three-way handshake (TCP)

Antes de trocar dados, o TCP abre a conexão em 3 passos. Capturado com `tcpdump`
durante uma conexão SSH:

**Comando:**
```bash
sudo tcpdump -i lo -n port 22
```
**Saída:**
```
127.0.0.1.49048 > 127.0.0.1.22: Flags [S],  ...   # SYN     "quero conectar"
127.0.0.1.22 > 127.0.0.1.49048: Flags [S.], ...   # SYN-ACK "ok, pode vir"
127.0.0.1.49048 > 127.0.0.1.22: Flags [.],  ...   # ACK     "fechado"
...
127.0.0.1.49048 > 127.0.0.1.22: Flags [F.], ...   # FIN     fecha a conexão
```
O cliente usa uma **porta efêmera** aleatória (49048); o servidor fica fixo na 22.

### Ataque relacionado: SYN flood
O atacante envia milhares de SYN e nunca completa o handshake. O servidor
guarda memória esperando ACKs que não chegam, até esgotar — um tipo de DoS.

---

## Reconhecimento com Nmap

O `ss` vê de dentro; o Nmap vê **de fora**, como um atacante. Ele manda SYN para
cada porta e interpreta a resposta: SYN-ACK = **open**, RST = **closed**,
sem resposta = **filtered** (firewall).

**Comando:**
```bash
nmap -sV 127.0.0.1
```
**Saída:**
```
PORT   STATE SERVICE VERSION
22/tcp open  ssh     OpenSSH 10.6p2 Debian 1 (protocol 2.0)
Not shown: 999 closed tcp ports (reset)
```
Detectar a **versão** (`-sV`) é o que permite cruzar com vulnerabilidades.

**Comando:**
```bash
nmap -sV --script vuln 127.0.0.1   # cruza a versão com CVEs conhecidas
```

### firewall: reject vs drop
- **reject** → responde "fechado" (atacante sabe que há máquina ali)
- **drop** → não responde (aparece "filtered"; mais seguro, não dá informação)

---

## Gestão de vulnerabilidades (CVE / CVSS)

Saber a versão de um serviço é ouro: cada versão tem falhas catalogadas.
- **CVE** — identificador único de uma vulnerabilidade (ex: CVE-2026-XXXXX).
- **CVSS** — nota de gravidade de 0 a 10 (9.0+ crítica, 7.0+ alta, 4.0+ média).
- **`*EXPLOIT*`** — já existe código público para explorar a falha.

### Lição: não confiar cegamente no scanner
O scanner compara só o **número da versão** e gera muitos **falsos positivos**
(ex: o Debian corrige a falha por *backport* mas mantém o número da versão).
O trabalho real é a **triagem**: investigar quais alarmes são reais, priorizar
pelos críticos com exploit público e descartar o ruído.

### Quando não há correção (0-day)
Falha pública sem patch disponível. A resposta são **controles compensatórios**:
restringir a porta no firewall, prender o serviço em `127.0.0.1`, desligar o que
não é essencial e monitorar de perto — defesa em profundidade.
