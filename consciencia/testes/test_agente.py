"""Testes da arquitetura (não usam a API). Correr com: python -m pytest testes"""
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from nucleo.agente import Agente
from nucleo.espaco_global import EspacoGlobal, Proposta
from nucleo.motor import MotorClaude, MotorOffline, SaidaMotor


def test_capacidade_limitada_e_competicao():
    e = EspacoGlobal(capacidade=2)
    d = e.competir(1, [Proposta("a", "x", 0.2), Proposta("b", "y", 0.9), Proposta("c", "z", 0.5)])
    assert [p.origem for p in d.vencedoras] == ["b", "c"]
    assert [p.origem for p in d.perdedoras] == ["a"]


def test_atencao_dependente_do_estado():
    e = EspacoGlobal(capacidade=1)
    e.ajustar_atencao({"a": 3.0})
    d = e.competir(1, [Proposta("a", "x", 0.4), Proposta("b", "y", 0.9)])
    assert d.vencedoras[0].origem == "a"


def test_estimulo_externo_ganha_atencao():
    ag = Agente(MotorOffline(semente=1))
    difusao, saida = ag.passo("Olá, como estás?")
    assert difusao.vencedoras[0].origem == "percecao"
    assert saida["resposta"]


def test_ciclo_interno_nao_fala():
    ag = Agente(MotorOffline(semente=1))
    _, saida = ag.passo(None)
    assert saida["resposta"] == ""


def test_memoria_recorda_e_nao_se_repete():
    ag = Agente(MotorOffline(semente=1))
    ag.passo("Gosto muito de café com canela")
    ag.passo("O tempo hoje está cinzento")
    lembrancas = ag.memoria.recordar("Lembras-te do café com canela?")
    assert lembrancas and "canela" in lembrancas[0]["texto"]
    for _ in range(5):
        ag.passo(None)
    assert not any(ep["texto"].count("Lembro-me") > 1 for ep in ag.memoria.episodios)


def test_surpresa_aumenta_ativacao():
    ag = Agente(MotorOffline(semente=1))
    ag.passo("Gosto de café")
    antes = ag.afeto.ativacao
    ag.passo("Os vulcões da Islândia entraram em erupção")
    assert ag.predicao.ultimo_erro > 0.7
    assert ag.afeto.ativacao > antes


def test_persistencia(tmp_path):
    f = tmp_path / "estado.json"
    ag = Agente(MotorOffline(semente=1), f)
    ag.passo("Lembra-te de mim: chamo-me Rita")
    novo = Agente(MotorOffline(semente=1), f)
    assert novo.ciclo == 1
    assert novo.memoria.recordar("Rita")


def test_motor_claude_le_saida_estruturada(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "teste")
    motor = MotorClaude()
    saida = SaidaMotor(pensamento="Penso.", resposta="Olá!", confianca=1.7, valencia=-3,
                       previsao="vai perguntar algo", novo_objetivo="")
    pedidos = []

    def parse_falso(**kw):
        pedidos.append(kw)
        return SimpleNamespace(stop_reason="end_turn", parsed_output=saida)

    monkeypatch.setattr(motor.cliente.beta.messages, "parse", parse_falso)
    r = motor.gerar("[percecao] Alguém disse: «olá»", "", "estado", True)
    assert r["resposta"] == "Olá!" and r["confianca"] == 1 and r["valencia"] == -1
    assert pedidos[0]["model"] == "claude-opus-5-5"
    assert len(motor.conversa) == 2


def test_motor_claude_recusa(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "teste")
    motor = MotorClaude()
    monkeypatch.setattr(motor.cliente.beta.messages, "parse",
                        lambda **kw: SimpleNamespace(stop_reason="refusal", parsed_output=None))
    r = motor.gerar("x", "", "estado", True)
    assert r["resposta"] == "" and r["confianca"] < 0.2
