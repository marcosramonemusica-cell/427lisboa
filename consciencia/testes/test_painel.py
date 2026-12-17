"""Testa o servidor do painel com o motor offline."""
import json
import sys
import threading
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import painel
from nucleo.motor import MotorOffline


def _pedido(base, caminho, corpo=None):
    dados = json.dumps(corpo).encode() if corpo is not None else None
    req = urllib.request.Request(base + caminho, data=dados, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=5) as r:
        return r.read().decode()


def test_painel_fala_pensa_e_mostra_historico(tmp_path, monkeypatch):
    monkeypatch.setattr(painel, "ESTADO", tmp_path / "estado.json")
    mente = painel.Mente(MotorOffline(semente=1))
    servidor = painel.criar_servidor(mente, 0)
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{servidor.server_address[1]}"
    try:
        assert "Painel da mente" in _pedido(base, "/")
        ciclo = json.loads(_pedido(base, "/falar", {"texto": "Olá!"}))
        assert ciclo["ciclo"] == 1 and ciclo["propostas"][0]["origem"] == "percecao"
        _pedido(base, "/pensar", {"n": 2})
        h = json.loads(_pedido(base, "/historico"))
        assert len(h["ciclos"]) == 3 and h["info"]["capacidade"] == 2
        info = json.loads(_pedido(base, "/devaneio", {"ativo": True, "intervalo": 1}))
        assert info["devaneio"]["ativo"] and info["devaneio"]["intervalo"] == 2
        _pedido(base, "/devaneio", {"ativo": False})
        _pedido(base, "/esquecer", {})
        assert json.loads(_pedido(base, "/historico"))["ciclos"] == []
    finally:
        servidor.shutdown()
