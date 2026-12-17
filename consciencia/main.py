"""Consola para conversar com o agente e ver o que se passa "lá dentro".

Uso:
    python main.py              # usa o Claude se houver credenciais
    python main.py --offline    # sem API, só a arquitetura

Comandos na conversa:
    /pensar N   corre N ciclos internos sem estímulo (devaneio)
    /estado     mostra o estado interno completo
    /esquecer   apaga a memória e recomeça
    /sair       termina
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from nucleo.agente import Agente
from nucleo.motor import MotorClaude, MotorOffline

ESTADO = Path(__file__).parent / "dados" / "estado.json"
CINZA, AZUL, VERDE, RESET = "\033[90m", "\033[94m", "\033[92m", "\033[0m"


def tem_credenciais() -> bool:
    return bool(os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN")
                or (Path.home() / ".config" / "anthropic").exists())


def mostrar(difusao, saida, detalhe: bool) -> None:
    if detalhe:
        print(f"{CINZA}── ciclo {difusao.ciclo} ──")
        for pont, prop, venceu in difusao.pontuacoes:
            print(f"  {'★' if venceu else ' '} {pont:.2f}  [{prop.origem}] {prop.conteudo[:70]}")
        print(RESET, end="")
    print(f"{AZUL}  (pensa) {saida.get('pensamento', '')}{RESET}")
    if saida.get("resposta"):
        print(f"{VERDE}agente> {saida['resposta']}{RESET}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Agente com arquitetura inspirada nas teorias da consciência")
    ap.add_argument("--offline", action="store_true", help="não usar a API do Claude")
    ap.add_argument("--silencioso", action="store_true", help="esconder a competição pela atenção")
    args = ap.parse_args()

    if args.offline or not tem_credenciais():
        if not args.offline:
            print("Sem credenciais do Claude: a usar o modo offline. (Corre `ant auth login` ou define ANTHROPIC_API_KEY.)")
        motor = MotorOffline()
    else:
        motor = MotorClaude()
    agente = Agente(motor, ESTADO)
    print(f"Motor: {motor.nome}. Ciclo atual: {agente.ciclo}. Escreve /sair para terminar.\n")

    while True:
        try:
            linha = input("tu> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not linha:
            continue
        if linha == "/sair":
            break
        if linha == "/estado":
            print(agente.resumo_estado())
            print(json.dumps(agente.objetivos.estado(), ensure_ascii=False, indent=1))
            continue
        if linha == "/esquecer":
            ESTADO.unlink(missing_ok=True)
            agente = Agente(motor, ESTADO)
            print("Memória apagada.")
            continue
        if linha.startswith("/pensar"):
            partes = linha.split()
            n = int(partes[1]) if len(partes) > 1 and partes[1].isdigit() else 3
            for _ in range(n):
                mostrar(*agente.passo(None), not args.silencioso)
            continue
        mostrar(*agente.passo(linha), not args.silencioso)


if __name__ == "__main__":
    main()
