"""O agente: junta os módulos, o espaço global e o motor num ciclo cognitivo."""
from __future__ import annotations

import json
from pathlib import Path

from .espaco_global import Difusao, EspacoGlobal
from .modulos import (Afeto, Contexto, EsquemaAtencao, Memoria, Metacognicao,
                      Objetivos, Percecao, Predicao)


class Agente:
    def __init__(self, motor, ficheiro_estado: Path | None = None, capacidade: int = 2) -> None:
        self.motor = motor
        self.ficheiro = ficheiro_estado
        self.espaco = EspacoGlobal(capacidade)
        self.afeto = Afeto()
        self.memoria = Memoria()
        self.metacognicao = Metacognicao()
        self.esquema = EsquemaAtencao()
        self.predicao = Predicao()
        self.objetivos = Objetivos()
        self.modulos = [Percecao(), self.afeto, self.memoria, self.objetivos,
                        self.predicao, self.metacognicao, self.esquema]
        self.ciclo = 0
        self.carregar()

    # ---------- o ciclo cognitivo ----------
    def passo(self, estimulo: str | None = None) -> tuple[Difusao, dict]:
        """Um ciclo: propor -> competir -> difundir -> exprimir -> reagir."""
        self.ciclo += 1
        ctx = Contexto(self.ciclo, estimulo, self.espaco.ultima)

        # 1. Todos os módulos propõem em paralelo (GWT-1).
        propostas = [p for m in self.modulos for p in m.propor(ctx)]
        # 2. A atenção depende do estado (GWT-4, AST-1) e há competição (GWT-2).
        self.espaco.ajustar_atencao(self.esquema.pesos_sugeridos(self.afeto))
        difusao = self.espaco.competir(self.ciclo, propostas)
        # 3. O motor de linguagem exprime o conteúdo consciente.
        saida = self.motor.gerar(
            consciente=difusao.texto(),
            inconsciente="\n".join(f"[{p.origem}] {p.conteudo}" for p in difusao.perdedoras),
            estado=self.resumo_estado(),
            externo=estimulo is not None,
        )
        ctx.saida_motor.update(saida)
        # 4. Difusão global: todos os módulos reagem (GWT-3, recorrência RPT-1).
        for m in self.modulos:
            m.receber(difusao, ctx)
        self.guardar()
        return difusao, saida

    # ---------- para o painel ----------
    def instantaneo(self, difusao: Difusao, saida: dict, estimulo: str | None) -> dict:
        """Tudo o que aconteceu num ciclo, em JSON, para o painel web."""
        return {
            "ciclo": self.ciclo,
            "estimulo": estimulo,
            "propostas": [
                {"origem": p.origem, "conteudo": p.conteudo, "pontuacao": s, "venceu": v}
                for s, p, v in difusao.pontuacoes
            ],
            "pensamento": saida.get("pensamento", ""),
            "resposta": saida.get("resposta", ""),
            "confianca": saida.get("confianca"),
            "afeto": self.afeto.estado(),
            "atencao": {"historico": list(self.esquema.historico), "descricao": self.esquema.descricao(),
                        "pesos": dict(self.espaco.pesos_atencao)},
            "previsao": self.predicao.previsao,
            "erro_previsao": self.predicao.ultimo_erro if estimulo else None,
            "confianca_media": round(self.metacognicao.media(), 3),
            "objetivos": self.objetivos.objetivos,
            "memorias": len(self.memoria.episodios),
        }

    # ---------- modelo de si ----------
    def resumo_estado(self) -> str:
        a = self.afeto.estado()
        objs = ", ".join(o["descricao"] for o in self.objetivos.objetivos)
        return (
            f"Afeto: {a['rotulo']} (valência {a['valencia']}, ativação {a['ativacao']}, "
            f"curiosidade {a['curiosidade']})\n"
            f"Objetivos: {objs}\n"
            f"Confiança média recente: {self.metacognicao.media():.2f}\n"
            f"Atenção: {self.esquema.descricao()}\n"
            f"Última previsão: {self.predicao.previsao or '(nenhuma)'}\n"
            f"Ciclo: {self.ciclo}; memórias guardadas: {len(self.memoria.episodios)}"
        )

    # ---------- persistência ----------
    def guardar(self) -> None:
        if not self.ficheiro:
            return
        dados = {"ciclo": self.ciclo, "modulos": {m.nome: m.estado() for m in self.modulos}}
        self.ficheiro.parent.mkdir(parents=True, exist_ok=True)
        self.ficheiro.write_text(json.dumps(dados, ensure_ascii=False, indent=1))

    def carregar(self) -> None:
        if not self.ficheiro or not self.ficheiro.exists():
            return
        dados = json.loads(self.ficheiro.read_text())
        self.ciclo = dados.get("ciclo", 0)
        for m in self.modulos:
            m.carregar(dados.get("modulos", {}).get(m.nome, {}))
