# 🛡️ lab-cyber

Laboratório prático de segurança da informação, montado do zero para estudar
ataque e defesa em ambiente isolado e controlado.
Cada tópico tem um writeup com o que foi testado, o resultado e, principalmente,
**como a falha é corrigida**.

> *A hands-on information-security lab, built from scratch to study attack and
> defense in an isolated, controlled environment. Each topic has a writeup
> covering what was tested, the result, and — most importantly — **how the flaw
> is fixed**.*

---

## 🧪 Ambiente / Lab setup

- **Host:** Windows + VirtualBox
- **Máquina de testes / Test machine:** Kali Linux (VM, rede isolada / isolated network)
- **Alvos / Targets:** a própria VM e o OWASP Juice Shop (via Docker)

⚠️ **Todos os testes foram feitos contra máquinas próprias ou alvos de treino
autorizados (OWASP Juice Shop, scanme.nmap.org).** Nunca contra sistemas de
terceiros.

> *All tests were performed against my own machines or authorized practice
> targets. Never against third-party systems.*

---

## 📚 Índice / Index

| # | Tópico / Topic | Conteúdo / Covers |
|---|----------------|-------------------|
| 01 | Linux, permissões e hashes | permissões de arquivo, `/etc/shadow`, hashing, salt |
| 02 | Brute force e detecção | John the Ripper, Hydra, análise de logs, detector em Python |
| 03 | Redes e reconhecimento | TCP/IP, three-way handshake, Nmap, CVE/CVSS |
| 04 | OWASP / Juice Shop | SQL Injection, XSS, falhas de criptografia, controle de acesso |

---

## 🧰 Scripts

- [`scripts/detector.py`](scripts/detector.py) — detector de brute force por
  análise de logs do SSH (janela de tempo).

---

## 🎯 Objetivo / Goal

Repositório de estudo para desenvolver base em cibersegurança: redes, Linux,
scripting e fundamentos de segurança ofensiva e defensiva.

> *A study repository to build a foundation in cybersecurity: networking, Linux,
> scripting, and offensive & defensive security fundamentals.*
