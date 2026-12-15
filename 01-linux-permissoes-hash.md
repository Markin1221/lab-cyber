# 01 — Linux: permissões e hashes

## Objetivo
Entender o sistema de permissões do Linux e como as senhas são armazenadas —
base de autenticação e autorização.

> Convenção: blocos de **Comando** mostram o que foi digitado; blocos de
> **Saída** mostram o que o terminal retornou.

---

## Permissões de arquivo

Toda permissão no Linux segue o formato `-rw-r--r--`, lido em blocos:

```
-   rw-   r--   r--
│    │     │     └─ outros (qualquer usuário)
│    │     └─────── grupo
│    └───────────── dono
└────────────────── tipo (- arquivo, d diretório)
```

Cada bloco: `r` (ler) = 4, `w` (escrever) = 2, `x` (executar) = 1.
Somando por bloco se obtém a notação numérica usada no `chmod`.

**Comando:**
```bash
echo "senha123" > segredo.txt
ls -l segredo.txt
```
**Saída:**
```
-rw-rw-r-- 1 kali kali 6 Dec 12 00:38 segredo.txt
```
Qualquer usuário consegue ler. Restringindo com `chmod 600`:

**Comando:**
```bash
chmod 600 segredo.txt
ls -l segredo.txt
```
**Saída:**
```
-rw------- 1 kali kali 6 Dec 12 00:38 segredo.txt
```
Agora só o dono lê e escreve.

### Conceito: princípio do menor privilégio
Dar apenas o acesso estritamente necessário. O `chmod 600` aplica isso: o
"segredo" deixa de ser legível por outros usuários.

---

## Onde ficam as senhas

- **`/etc/passwd`** — dados dos usuários, legível por todos. O campo de senha é
  só um `x` (a senha foi movida para outro arquivo).
- **`/etc/shadow`** — os hashes das senhas, legível **só pelo root**.

**Comando:**
```bash
cat /etc/passwd | grep kali
```
**Saída:**
```
kali:x:1000:1000::/home/kali:/usr/bin/zsh
```
Campos separados por `:` — usuário, senha (`x` = em outro arquivo), UID, GID,
descrição, home, shell.

**Comando:**
```bash
ls -l /etc/passwd /etc/shadow
```
**Saída:**
```
-rw-r--r-- 1 root root   ... /etc/passwd    # todos leem
-rw-r----- 1 root shadow ... /etc/shadow    # só root (e grupo shadow)
```

### Por que o shadow é protegido?
Mesmo sendo hash (mão única), se qualquer usuário pudesse ler o arquivo, copiaria
os hashes e tentaria quebrá-los por brute force localmente, sem ninguém perceber.
Trancar o arquivo é **defesa em camadas**: protege o hash *e* o acesso a ele.

---

## Anatomia de um hash do shadow

**Comando:**
```bash
sudo cat /etc/shadow | grep kali
```
**Saída:**
```
kali:$y$j9T$iIL8M.7PHCXEwN1cHMFm01$XJuSJDjWdz2JG3qDv9JYtWbf9m4...:20735:0:99999:7:::
```

```
$y$   j9T   iIL8M...01   XJuSJ...QkD
 │     │        │           └─ hash da senha
 │     │        └─ salt (valor aleatório)
 │     └─ parâmetros do algoritmo
 └─ algoritmo ($y$ = yescrypt)
```

### Conceitos-chave
- **Hash ≠ criptografia.** Criptografia tem volta (chave); hash é mão única.
- **Salt:** valor aleatório misturado à senha antes do hash. Faz duas senhas
  iguais gerarem hashes diferentes, inutilizando tabelas pré-computadas.
- **UID 0 = root.** Qualquer usuário com UID 0 tem controle total:

**Comando:**
```bash
grep ":0:" /etc/passwd
```
**Saída:**
```
root:x:0:0:root:/root:/usr/bin/bash
```
