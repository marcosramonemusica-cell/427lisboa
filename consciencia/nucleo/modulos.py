"""Módulos especialistas que trabalham em paralelo (GWT-1).

Cada módulo:
- `propor(contexto)` devolve propostas para o espaço global;
- `receber(difusao, contexto)` reage ao que ganhou a atenção (recorrência, RPT-1).
"""
from __future__ import annotations

import re
import time
from collections import deque
from dataclasses import dataclass, field

from .espaco_global import Difusao, Proposta

PALAVRAS_POSITIVAS = {
    "bom", "boa", "obrigado", "obrigada", "gosto", "adoro", "feliz", "ótimo",
    "otimo", "incrível", "incrivel", "fixe", "bonito", "sim", "perfeito", "amor",
}
PALAVRAS_NEGATIVAS = {
    "mau", "má", "triste", "odeio", "detesto", "errado", "não", "nao", "pior",
    "medo", "raiva", "chato", "aborrecido", "horrível", "horrivel", "morte",
}
PARAGENS = {
    "a", "o", "e", "de", "do", "da", "que", "um", "uma", "é", "em", "para",
    "com", "os", "as", "no", "na", "se", "eu", "tu", "me", "te", "isso", "isto",
}


def palavras(texto: str) -> set[str]:
    return {p for p in re.findall(r"\w+", texto.lower()) if p not in PARAGENS and len(p) > 2}


@dataclass
class Contexto:
    """Informação partilhada por todos os módulos num ciclo."""

    ciclo: int
    estimulo: str | None          # mensagem externa (None = ciclo interno)
    ultima_difusao: Difusao | None
    saida_motor: dict = field(default_factory=dict)


class Modulo:
    nome = "modulo"

    def propor(self, ctx: Contexto) -> list[Proposta]:
        return []

    def receber(self, difusao: Difusao, ctx: Contexto) -> None:
        pass

    def estado(self) -> dict:
        return {}

    def carregar(self, dados: dict) -> None:
        pass


class Percecao(Modulo):
    """Transforma o estímulo externo numa proposta muito saliente."""

    nome = "percecao"

    def propor(self, ctx: Contexto) -> list[Proposta]:
        if not ctx.estimulo:
            return []
        return [Proposta(self.nome, f"Alguém disse: «{ctx.estimulo}»", 0.95, {"externo": True})]


class Afeto(Modulo):
    """Estado emocional funcional: valência, ativação e curiosidade.

    Não são sentimentos: são variáveis que mudam o comportamento (atenção,
    tom da resposta), como as emoções fazem nos animais.
    """

    nome = "afeto"

    def __init__(self) -> None:
        self.valencia = 0.0      # -1 (negativo) .. 1 (positivo)
        self.ativacao = 0.3      # 0 (calmo) .. 1 (agitado)
        self.curiosidade = 0.6   # 0 .. 1

    def rotulo(self) -> str:
        if self.ativacao > 0.6:
            return "entusiasmado" if self.valencia >= 0 else "inquieto"
        if self.valencia > 0.3:
            return "contente"
        if self.valencia < -0.3:
            return "em baixo"
        return "curioso" if self.curiosidade > 0.6 else "sereno"

    def propor(self, ctx: Contexto) -> list[Proposta]:
        intensidade = abs(self.valencia) * 0.5 + self.ativacao * 0.5
        return [Proposta(self.nome, f"Sinto-me {self.rotulo()} (estado funcional).", intensidade)]

    def receber(self, difusao: Difusao, ctx: Contexto) -> None:
        # Decaimento lento para o repouso (homeostase).
        self.valencia *= 0.9
        self.ativacao = 0.3 + (self.ativacao - 0.3) * 0.85
        texto = " ".join(p.conteudo for p in difusao.vencedoras)
        ps = palavras(texto) | set(re.findall(r"\w+", texto.lower()))
        self.valencia += 0.15 * len(ps & PALAVRAS_POSITIVAS) - 0.15 * len(ps & PALAVRAS_NEGATIVAS)
        if ctx.estimulo:
            self.ativacao += 0.15
        # O motor de linguagem pode dar uma avaliação afetiva mais fina.
        if "valencia" in ctx.saida_motor:
            self.valencia = 0.6 * self.valencia + 0.4 * float(ctx.saida_motor["valencia"])
        # Erro de previsão alto (surpresa) aumenta ativação e curiosidade.
        surpresa = ctx.saida_motor.get("_surpresa", 0.0)
        self.ativacao += 0.2 * surpresa
        self.curiosidade = min(1.0, self.curiosidade * 0.95 + 0.25 * surpresa + 0.03)
        self.valencia = max(-1.0, min(1.0, self.valencia))
        self.ativacao = max(0.0, min(1.0, self.ativacao))

    def estado(self) -> dict:
        return {"valencia": round(self.valencia, 3), "ativacao": round(self.ativacao, 3),
                "curiosidade": round(self.curiosidade, 3), "rotulo": self.rotulo()}

    def carregar(self, dados: dict) -> None:
        self.valencia = dados.get("valencia", self.valencia)
        self.ativacao = dados.get("ativacao", self.ativacao)
        self.curiosidade = dados.get("curiosidade", self.curiosidade)


class Memoria(Modulo):
    """Memória episódica: guarda o que foi consciente e recorda o que é relevante."""

    nome = "memoria"

    def __init__(self, limite: int = 500) -> None:
        self.episodios: list[dict] = []
        self.limite = limite

    def recordar(self, pista: str, n: int = 1) -> list[dict]:
        alvo = palavras(pista)
        if not alvo:
            return []
        pontuados = []
        for ep in self.episodios:
            comum = alvo & set(ep["palavras"])
            if comum:
                pontuados.append((len(comum) / len(alvo), ep))
        pontuados.sort(key=lambda par: par[0], reverse=True)
        return [ep for _, ep in pontuados[:n]]

    def propor(self, ctx: Contexto) -> list[Proposta]:
        pista = ctx.estimulo or (ctx.ultima_difusao.texto() if ctx.ultima_difusao else "")
        lembrancas = self.recordar(pista)
        return [
            Proposta(self.nome, f"Lembro-me (ciclo {ep['ciclo']}): {ep['texto'].replace(chr(10), ' / ')[:160]}", 0.35 + 0.4 * min(1, len(ep["palavras"]) / 10))
            for ep in lembrancas
        ]

    def receber(self, difusao: Difusao, ctx: Contexto) -> None:
        # Só se guarda o que é novo: recordações não são guardadas outra vez
        # (evita memórias de memórias de memórias).
        texto = "\n".join(f"[{p.origem}] {p.conteudo}" for p in difusao.vencedoras if p.origem != self.nome)
        if not texto:
            return
        self.episodios.append({"ciclo": ctx.ciclo, "quando": time.time(), "texto": texto,
                               "pensamento": ctx.saida_motor.get("pensamento", ""),
                               "palavras": sorted(palavras(texto))})
        self.episodios = self.episodios[-self.limite :]

    def estado(self) -> dict:
        return {"episodios": self.episodios}

    def carregar(self, dados: dict) -> None:
        self.episodios = dados.get("episodios", [])


class Objetivos(Modulo):
    """Agência (AE-1): objetivos persistentes que orientam a atenção."""

    nome = "objetivos"

    def __init__(self) -> None:
        self.objetivos: list[dict] = [
            {"descricao": "compreender a pessoa com quem falo", "progresso": 0.0},
            {"descricao": "perceber melhor os meus próprios estados internos", "progresso": 0.0},
        ]

    def propor(self, ctx: Contexto) -> list[Proposta]:
        pendentes = [o for o in self.objetivos if o["progresso"] < 1.0]
        if not pendentes:
            return []
        o = min(pendentes, key=lambda x: x["progresso"])
        return [Proposta(self.nome, f"Quero {o['descricao']}.", 0.3 + 0.4 * (1 - o["progresso"]))]

    def receber(self, difusao: Difusao, ctx: Contexto) -> None:
        novo = ctx.saida_motor.get("novo_objetivo")
        if novo and all(novo != o["descricao"] for o in self.objetivos):
            self.objetivos.append({"descricao": novo, "progresso": 0.0})
            self.objetivos = self.objetivos[-6:]
        for o in self.objetivos:
            if any(o["descricao"] in p.conteudo for p in difusao.vencedoras):
                o["progresso"] = min(1.0, o["progresso"] + 0.05)

    def estado(self) -> dict:
        return {"objetivos": self.objetivos}

    def carregar(self, dados: dict) -> None:
        self.objetivos = dados.get("objetivos", self.objetivos)


class Predicao(Modulo):
    """Processamento preditivo (PP-1): prevê o que vem a seguir e mede o erro."""

    nome = "predicao"

    def __init__(self) -> None:
        self.previsao = ""
        self.ultimo_erro = 0.0

    def erro(self, real: str) -> float:
        a, b = palavras(self.previsao), palavras(real)
        if not a or not b:
            return 0.5
        return 1.0 - len(a & b) / len(a | b)

    def propor(self, ctx: Contexto) -> list[Proposta]:
        if ctx.estimulo and self.previsao:
            self.ultimo_erro = self.erro(ctx.estimulo)
            ctx.saida_motor["_surpresa"] = self.ultimo_erro
            if self.ultimo_erro > 0.7:
                return [Proposta(self.nome, f"Isto surpreende-me: esperava algo como «{self.previsao[:80]}».", 0.4 + 0.4 * self.ultimo_erro)]
        return []

    def receber(self, difusao: Difusao, ctx: Contexto) -> None:
        if ctx.saida_motor.get("previsao"):
            self.previsao = ctx.saida_motor["previsao"]

    def estado(self) -> dict:
        return {"previsao": self.previsao, "ultimo_erro": round(self.ultimo_erro, 3)}

    def carregar(self, dados: dict) -> None:
        self.previsao = dados.get("previsao", "")


class Metacognicao(Modulo):
    """Monitorização de ordem superior (HOT-2/HOT-3).

    Avalia a confiança nas próprias representações e assinala quando o agente
    está a "inventar" (confiança baixa) ou a repetir-se.
    """

    nome = "metacognicao"

    def __init__(self) -> None:
        self.confiancas: deque[float] = deque(maxlen=10)
        self.alertas: list[str] = []

    def media(self) -> float:
        return sum(self.confiancas) / len(self.confiancas) if self.confiancas else 0.5

    def propor(self, ctx: Contexto) -> list[Proposta]:
        props = []
        if self.confiancas and self.confiancas[-1] < 0.4:
            props.append(Proposta(self.nome, "Não tenho a certeza do que pensei há pouco; posso estar enganado.", 0.6))
        if self.alertas:
            props.append(Proposta(self.nome, self.alertas[-1], 0.5))
            self.alertas.clear()
        return props

    def receber(self, difusao: Difusao, ctx: Contexto) -> None:
        if "confianca" in ctx.saida_motor:
            self.confiancas.append(float(ctx.saida_motor["confianca"]))
        ultimos = [p.origem for p in difusao.vencedoras]
        if len(set(ultimos)) == 1 and len(ultimos) > 1:
            self.alertas.append(f"Reparo que a minha atenção está presa em «{ultimos[0]}».")

    def estado(self) -> dict:
        return {"confianca_media": round(self.media(), 3), "historico": list(self.confiancas)}

    def carregar(self, dados: dict) -> None:
        self.confiancas.extend(dados.get("historico", []))


class EsquemaAtencao(Modulo):
    """Esquema de atenção (AST-1, Graziano): um modelo simplificado da própria atenção.

    Regista a que é que o agente prestou atenção e usa isso para se descrever
    ("estou concentrado em...") e para controlar a atenção seguinte.
    """

    nome = "esquema_atencao"

    def __init__(self) -> None:
        self.historico: deque[str] = deque(maxlen=12)

    def foco_dominante(self) -> str | None:
        if not self.historico:
            return None
        return max(set(self.historico), key=self.historico.count)

    def descricao(self) -> str:
        foco = self.foco_dominante()
        return f"A minha atenção tem estado sobretudo em «{foco}»." if foco else "Ainda não sei onde está a minha atenção."

    def propor(self, ctx: Contexto) -> list[Proposta]:
        if ctx.ciclo % 4 == 0 and self.historico:
            return [Proposta(self.nome, self.descricao(), 0.4)]
        return []

    def receber(self, difusao: Difusao, ctx: Contexto) -> None:
        for p in difusao.vencedoras:
            self.historico.append(p.origem)

    def pesos_sugeridos(self, afeto: Afeto) -> dict[str, float]:
        """Controlo da atenção: contraria fixações e segue o estado afetivo."""
        pesos = {}
        foco = self.foco_dominante()
        if foco and self.historico.count(foco) > 6:
            pesos[foco] = 0.7
        pesos["memoria"] = 0.8 + 0.6 * afeto.curiosidade
        pesos["afeto"] = 0.7 + 0.8 * afeto.ativacao
        pesos["predicao"] = 0.7 + 0.4 * afeto.curiosidade
        return pesos

    def estado(self) -> dict:
        return {"historico": list(self.historico), "descricao": self.descricao()}

    def carregar(self, dados: dict) -> None:
        self.historico.extend(dados.get("historico", []))
