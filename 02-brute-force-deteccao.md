# 02 — Brute force e detecção

## Objetivo
Entender como funciona um ataque de brute force contra senhas e, do lado da
defesa, como detectá-lo analisando logs.

> Convenção: blocos de **Comando** mostram o que foi digitado; blocos de
> **Saída** mostram o que o terminal retornou.

---

## Parte 1 — Quebra de hash offline (John the Ripper)

O Linux guarda os hashes das senhas em `/etc/shadow` (legível só pelo root).
Um hash **não tem volta** (função de mão única): para "quebrar", o atacante
testa senha por senha, calcula o hash de cada uma e compara.

Criei um usuário de teste com senha fraca e extraí o hash:

**Comando:**
```bash
sudo useradd -m vitima
sudo passwd vitima          # senha: 123456
sudo grep vitima /etc/shadow > hash.txt
john --wordlist=/usr/share/wordlists/rockyou.txt hash.txt
```
**Saída:**
```
123456           (vitima)
1g 0:00:00:00 DONE ...
```
A `rockyou.txt` é uma wordlist com ~14 milhões de senhas reais vazadas.

### Aprendizado: a força do hash importa
- O `/etc/shadow` usa **yescrypt**, um hash lento de propósito (~116 tentativas/s
  na VM). Isso torna o brute force inviável para senhas fortes.
- Já um hash **MD5 sem salt** (visto depois no Juice Shop) roda a
  **>1.000.000 tentativas/s** — quebra senha fraca em menos de 1 segundo.

Senha fraca + hash fraco = quebra instantânea.
Senha forte + hash forte = inviável.

---

## Parte 2 — Ataque online (Hydra)

Diferente do brute force offline (já tenho o hash), o ataque **online** tenta
logar direto no serviço. Liguei o SSH no lab e ataquei a própria máquina:

**Comando:**
```bash
sudo systemctl start ssh
hydra -l kali -P /usr/share/wordlists/rockyou.txt ssh://127.0.0.1 -t 4 -f
```

Isso gerou dezenas de falhas de login registradas no log do sistema — o rastro
que a defesa procura:

**Comando:**
```bash
sudo journalctl -u ssh --no-pager | grep "Failed password" | tail
```
**Saída:**
```
Dec 12 21:18:52 kali sshd-session[124861]: Failed password for kali from 127.0.0.1 port 47488 ssh2
Dec 12 21:18:54 kali sshd-session[124928]: Failed password for kali from 127.0.0.1 port 47502 ssh2
Dec 12 21:18:54 kali sshd-session[124899]: Failed password for kali from 127.0.0.1 port 47494 ssh2
...
```
Várias falhas no mesmo segundo = nenhum humano digita senha tão rápido.

---

## Parte 3 — Detecção (lado blue team)

Escrevi um detector em Python ([`scripts/detector.py`](scripts/detector.py)) que:
1. lê os logs do SSH (`journalctl -u ssh`);
2. extrai IP e horário de cada "Failed password";
3. conta falhas por IP dentro de uma **janela de tempo** (ex: 5 falhas em 60s);
4. dispara alerta quando passa do limite.

**Comando:**
```bash
sudo python3 scripts/detector.py
```
**Saída:**
```
=== Detector de brute force (janela de tempo) ===

[ALERTA] 127.0.0.1: 49 falhas em 60s
```

### Conceitos
- **Threshold (limite):** muito baixo gera falso positivo; muito alto deixa o
  ataque passar. Calibrar é metade do trabalho de quem monitora.
- **Janela de tempo:** o que define ataque não é o total de falhas, é a
  **velocidade** (muitas num intervalo curto). Por isso o detector conta por
  janela, não o total histórico.

---

## Defesas contra brute force
- Senhas fortes + hash forte com salt (yescrypt, bcrypt, argon2)
- Bloqueio após N tentativas (fail2ban)
- MFA (segundo fator)
- Expor o serviço só a quem precisa (não em `0.0.0.0`)
- Monitoramento de logs (como o detector acima)
