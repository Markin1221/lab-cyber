#!/usr/bin/env python3
"""
Detector de brute force por analise de logs do SSH.
Le os logs do journald, conta falhas de login por IP dentro de uma
janela de tempo e dispara alerta quando passa do limite.

Uso: sudo python3 detector.py
"""
import subprocess
from collections import defaultdict
from datetime import datetime

LIMITE = 5        # numero de falhas para alertar
JANELA = 60       # dentro de quantos segundos

saida = subprocess.run(
    ["journalctl", "-u", "ssh", "--no-pager"],
    capture_output=True, text=True
).stdout

# guarda uma lista de horarios de falha para cada IP
horarios = defaultdict(list)

for linha in saida.splitlines():
    if "Failed password" in linha:
        partes = linha.split()
        ip = partes[partes.index("from") + 1]
        txt = f"{partes[0]} {partes[1]} {partes[2]}"
        quando = datetime.strptime(txt, "%b %d %H:%M:%S")
        horarios[ip].append(quando)

print("=== Detector de brute force (janela de tempo) ===\n")
for ip, lista in horarios.items():
    lista.sort()
    for i in range(len(lista)):
        dentro = [t for t in lista if 0 <= (t - lista[i]).total_seconds() <= JANELA]
        if len(dentro) >= LIMITE:
            print(f"[ALERTA] {ip}: {len(dentro)} falhas em {JANELA}s")
            break
    else:
        print(f"[ok] {ip}: {len(lista)} falhas, nada concentrado")
