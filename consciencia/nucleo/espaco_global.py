"""Espaço de trabalho global (Global Workspace Theory, Baars/Dehaene).

Indicadores do relatório Butlin et al. (2023) cobertos aqui:
- GWT-2: espaço de capacidade limitada (só `capacidade` propostas entram por ciclo).
- GWT-3: difusão global (o conteúdo vencedor é enviado a todos os módulos).
- GWT-4: atenção dependente do estado (os pesos de atenção mudam com o afeto
  e os objetivos, não são fixos).
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Proposta:
    """Um conteúdo que um módulo quer pôr na "consciência" do agente."""

    origem: str          # nome do módulo que a propôs
    conteudo: str        # o conteúdo em linguagem natural
    saliencia: float     # quão importante o módulo acha que é (0..1)
    dados: dict = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.saliencia = max(0.0, min(1.0, self.saliencia))


@dataclass
class Difusao:
    """O que ganhou a competição num ciclo e é transmitido a todos."""

    ciclo: int
    vencedoras: list[Proposta]
    perdedoras: list[Proposta]
    pontuacoes: list[tuple[float, Proposta, bool]]  # (pontuação, proposta, venceu)

    def texto(self) -> str:
        return "\n".join(f"[{p.origem}] {p.conteudo}" for p in self.vencedoras)


class EspacoGlobal:
    def __init__(self, capacidade: int = 2) -> None:
        self.capacidade = capacidade
        self.pesos_atencao: dict[str, float] = {}
        self.ultima: Difusao | None = None

    def peso(self, origem: str) -> float:
        return self.pesos_atencao.get(origem, 1.0)

    def ajustar_atencao(self, pesos: dict[str, float]) -> None:
        """GWT-4: o estado interno muda o que tende a ganhar atenção."""
        for origem, valor in pesos.items():
            self.pesos_atencao[origem] = max(0.1, min(3.0, valor))

    def competir(self, ciclo: int, propostas: list[Proposta]) -> Difusao:
        """Seleciona as propostas mais fortes. As restantes ficam inconscientes."""
        pontuadas = []
        for p in propostas:
            pontuacao = p.saliencia * self.peso(p.origem)
            # Inibição de repetição: o mesmo conteúdo do ciclo anterior perde força.
            if self.ultima and any(p.conteudo == v.conteudo for v in self.ultima.vencedoras):
                pontuacao *= 0.4
            pontuadas.append((pontuacao, p))
        pontuadas.sort(key=lambda par: par[0], reverse=True)
        vencedoras = [p for _, p in pontuadas[: self.capacidade]]
        perdedoras = [p for _, p in pontuadas[self.capacidade :]]
        pontuacoes = [(round(s, 3), p, i < self.capacidade) for i, (s, p) in enumerate(pontuadas)]
        self.ultima = Difusao(ciclo, vencedoras, perdedoras, pontuacoes)
        return self.ultima
