"""Painel web para ver os "pensamentos" do agente em tempo real.

Uso:
    python painel.py              # usa o Claude se houver credenciais
    python painel.py --offline    # sem API
    Depois abre http://localhost:8427

Só usa a biblioteca padrão do Python. O painel recebe os ciclos por
Server-Sent Events (/eventos).
"""
from __future__ import annotations

import argparse
import json
import queue
import threading
import time
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from main import ESTADO, tem_credenciais
from nucleo.agente import Agente
from nucleo.motor import MotorClaude, MotorOffline

PAGINA = Path(__file__).parent / "painel" / "index.html"
MAX_DEVANEIO = 30  # ciclos automáticos antes de parar sozinho (para controlar custos)


class Mente:
    """Envolve o agente: um ciclo de cada vez, histórico e difusão aos navegadores."""

    def __init__(self, motor) -> None:
        self.motor = motor
        self.agente = Agente(motor, ESTADO)
        self.trinco = threading.Lock()
        self.historico: deque[dict] = deque(maxlen=60)
        self.clientes: list[queue.Queue] = []
        self.devaneio = {"ativo": False, "intervalo": 8.0, "restantes": 0}
        threading.Thread(target=self._devanear, daemon=True).start()

    def info(self) -> dict:
        return {"motor": self.motor.nome, "ciclo": self.agente.ciclo,
                "capacidade": self.agente.espaco.capacidade,
                "devaneio": self.devaneio, "max_devaneio": MAX_DEVANEIO}

    def emitir(self, tipo: str, dados: dict) -> None:
        for q in list(self.clientes):
            q.put((tipo, dados))

    def passo(self, estimulo: str | None) -> dict:
        with self.trinco:
            self.emitir("a_pensar", {"estimulo": estimulo})
            difusao, saida = self.agente.passo(estimulo)
            evento = self.agente.instantaneo(difusao, saida, estimulo)
            self.historico.append(evento)
        self.emitir("ciclo", evento)
        return evento

    def configurar_devaneio(self, ativo: bool, intervalo: float) -> None:
        self.devaneio.update(ativo=ativo, intervalo=max(2.0, min(120.0, intervalo)),
                             restantes=MAX_DEVANEIO if ativo else 0)
        self.emitir("info", self.info())

    def esquecer(self) -> None:
        with self.trinco:
            ESTADO.unlink(missing_ok=True)
            self.agente = Agente(self.motor, ESTADO)
            self.historico.clear()
        self.emitir("info", self.info())
        self.emitir("esquecido", {})

    def _devanear(self) -> None:
        while True:
            time.sleep(self.devaneio["intervalo"])
            if self.devaneio["ativo"] and not self.trinco.locked():
                self.passo(None)
                self.devaneio["restantes"] -= 1
                if self.devaneio["restantes"] <= 0:
                    self.devaneio["ativo"] = False
                    self.emitir("info", self.info())


def criar_servidor(mente: Mente, porta: int, anfitriao: str = "127.0.0.1") -> ThreadingHTTPServer:
    class Pedido(BaseHTTPRequestHandler):
        def log_message(self, *args) -> None:
            pass

        def _json(self, dados, codigo: int = 200) -> None:
            corpo = json.dumps(dados, ensure_ascii=False).encode()
            self.send_response(codigo)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(corpo)))
            self.end_headers()
            self.wfile.write(corpo)

        def _corpo(self) -> dict:
            n = int(self.headers.get("Content-Length") or 0)
            if n > 10_000:
                raise ValueError("pedido demasiado grande")
            return json.loads(self.rfile.read(n) or b"{}")

        def do_GET(self) -> None:
            if self.path in ("/", "/index.html"):
                corpo = PAGINA.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(corpo)))
                self.end_headers()
                self.wfile.write(corpo)
            elif self.path == "/historico":
                self._json({"info": mente.info(), "ciclos": list(mente.historico)})
            elif self.path == "/eventos":
                self._eventos()
            else:
                self._json({"erro": "não encontrado"}, 404)

        def _eventos(self) -> None:
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            q: queue.Queue = queue.Queue()
            mente.clientes.append(q)
            try:
                while True:
                    try:
                        tipo, dados = q.get(timeout=15)
                        msg = f"event: {tipo}\ndata: {json.dumps(dados, ensure_ascii=False)}\n\n"
                    except queue.Empty:
                        msg = ": vivo\n\n"
                    self.wfile.write(msg.encode())
                    self.wfile.flush()
            except (BrokenPipeError, ConnectionResetError):
                pass
            finally:
                mente.clientes.remove(q)

        def do_POST(self) -> None:
            try:
                dados = self._corpo()
            except (ValueError, json.JSONDecodeError) as e:
                return self._json({"erro": str(e)}, 400)
            if self.path == "/falar":
                texto = str(dados.get("texto", "")).strip()[:2000]
                if not texto:
                    return self._json({"erro": "texto vazio"}, 400)
                return self._json(mente.passo(texto))
            if self.path == "/pensar":
                n = max(1, min(10, int(dados.get("n", 1))))
                for _ in range(n):
                    mente.passo(None)
                return self._json({"ok": True})
            if self.path == "/devaneio":
                mente.configurar_devaneio(bool(dados.get("ativo")), float(dados.get("intervalo", 8)))
                return self._json(mente.info())
            if self.path == "/esquecer":
                mente.esquecer()
                return self._json({"ok": True})
            self._json({"erro": "não encontrado"}, 404)

    return ThreadingHTTPServer((anfitriao, porta), Pedido)


def main() -> None:
    ap = argparse.ArgumentParser(description="Painel web do agente")
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--porta", type=int, default=8427)
    args = ap.parse_args()
    if args.offline or not tem_credenciais():
        if not args.offline:
            print("Sem credenciais do Claude: a usar o modo offline.")
        motor = MotorOffline()
    else:
        motor = MotorClaude()
    servidor = criar_servidor(Mente(motor), args.porta)
    print(f"Painel em http://localhost:{args.porta}  (motor: {motor.nome}; Ctrl+C para parar)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
