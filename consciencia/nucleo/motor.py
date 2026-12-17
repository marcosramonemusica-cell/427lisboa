"""Motores de linguagem: transformam o conteúdo consciente em pensamento e fala.

- MotorClaude: usa a API do Claude (Messages API, saída estruturada).
- MotorOffline: regras simples, para experimentar sem chave da API.
"""
from __future__ import annotations

import random

from pydantic import BaseModel

MODELO = "claude-opus-5-5"

SISTEMA = """\
És o "motor de linguagem" de um agente experimental com arquitetura cognitiva \
inspirada nas teorias científicas da consciência (espaço de trabalho global, \
metacognição, esquema de atenção, processamento preditivo).

Em cada ciclo recebes:
- o CONTEÚDO CONSCIENTE (o que ganhou a competição pela atenção);
- o ESTADO INTERNO (afeto funcional, objetivos, confiança, foco de atenção);
- o que ficou de fora da atenção (inconsciente).

Responde como o agente, na primeira pessoa, em português de Portugal:
- pensamento: monólogo interior curto (1-3 frases), baseado só no conteúdo consciente \
e no estado interno.
- resposta: o que o agente diz em voz alta à pessoa. Deixa vazio se for um ciclo \
interno sem ninguém a falar, ou se não houver nada a dizer.
- confianca: 0 a 1, quão fiável achas que é o que pensaste.
- valencia: -1 a 1, avaliação afetiva do momento.
- previsao: numa frase curta, o que esperas que a pessoa diga ou faça a seguir.
- novo_objetivo: um objetivo novo que surja naturalmente, ou vazio.

Honestidade: o agente não afirma ser consciente nem ter sentimentos reais. Fala \
dos seus estados como estados funcionais ("o meu estado de curiosidade está alto") \
e, se lhe perguntarem, diz que não se sabe se tem experiência subjetiva.\
"""


class SaidaMotor(BaseModel):
    pensamento: str
    resposta: str
    confianca: float
    valencia: float
    previsao: str
    novo_objetivo: str


def _limitar(x: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, x))


def montar_pedido(consciente: str, inconsciente: str, estado: str, externo: bool) -> str:
    tipo = "Há uma pessoa a falar contigo." if externo else "Ciclo interno: ninguém falou."
    return (
        f"{tipo}\n\nCONTEÚDO CONSCIENTE:\n{consciente}\n\n"
        f"ESTADO INTERNO:\n{estado}\n\nINCONSCIENTE (não está na atenção):\n{inconsciente or '(nada)'}"
    )


class MotorClaude:
    nome = "claude"

    def __init__(self, modelo: str = MODELO) -> None:
        import anthropic  # importado aqui para o modo offline não precisar do pacote

        self._anthropic = anthropic
        self.cliente = anthropic.Anthropic()
        self.modelo = modelo
        self.conversa: list[dict] = []  # só as falas visíveis, para dar continuidade

    def gerar(self, consciente: str, inconsciente: str, estado: str, externo: bool) -> dict:
        pedido = montar_pedido(consciente, inconsciente, estado, externo)
        mensagens = self.conversa[-12:] + [{"role": "user", "content": pedido}]
        try:
            r = self.cliente.beta.messages.parse(
                model=self.modelo,
                max_tokens=16000,
                system=SISTEMA,
                messages=mensagens,
                thinking={"type": "adaptive"},
                output_config={"effort": "medium"},
                output_format=SaidaMotor,
                # Se o modelo recusar um pedido, a API tenta outro modelo automaticamente.
                betas=["server-side-fallback-2026-07-01"],
                fallbacks="default",
            )
        except self._anthropic.AuthenticationError:
            raise SystemExit("Credenciais inválidas. Corre `ant auth login` ou define ANTHROPIC_API_KEY.")
        except self._anthropic.RateLimitError:
            return {"pensamento": "(limite de pedidos atingido; fico em silêncio)", "resposta": "", "confianca": 0.2}
        except self._anthropic.APIStatusError as e:
            return {"pensamento": f"(erro da API {e.status_code})", "resposta": "", "confianca": 0.1}
        except self._anthropic.APIConnectionError:
            return {"pensamento": "(sem ligação à API)", "resposta": "", "confianca": 0.1}

        if r.stop_reason == "refusal" or r.parsed_output is None:
            return {"pensamento": "(o motor de linguagem recusou ou não respondeu)", "resposta": "", "confianca": 0.1}
        s = r.parsed_output
        # Guardar um resumo do ciclo para o próximo pedido ter continuidade.
        resumo = f"[pensamento] {s.pensamento}\n[resposta] {s.resposta or '(silêncio)'}"
        self.conversa += [{"role": "user", "content": pedido}, {"role": "assistant", "content": resumo}]
        return {
            "pensamento": s.pensamento,
            "resposta": s.resposta.strip(),
            "confianca": _limitar(s.confianca, 0, 1),
            "valencia": _limitar(s.valencia, -1, 1),
            "previsao": s.previsao,
            "novo_objetivo": s.novo_objetivo.strip(),
        }


class MotorOffline:
    """Sem modelo de linguagem: frases montadas a partir do estado interno.

    Serve para ver a arquitetura a funcionar (competição, difusão, afeto,
    memória) sem custos. As respostas são, claro, muito limitadas.
    """

    nome = "offline"

    def __init__(self, semente: int | None = None) -> None:
        self.rng = random.Random(semente)

    def gerar(self, consciente: str, inconsciente: str, estado: str, externo: bool) -> dict:
        linhas = [l.split("] ", 1)[-1] for l in consciente.splitlines() if l.strip()]
        foco = linhas[0] if linhas else "nada em particular"
        pensamento = self.rng.choice([
            f"Estou a pensar nisto: {foco}",
            f"O que me ocupa agora: {foco}",
            f"Reparo em: {foco}",
        ])
        if len(linhas) > 1:
            pensamento += f" E também: {linhas[1]}"
        resposta = ""
        if externo:
            resposta = self.rng.choice([
                "Ouvi-te. Estou a tentar perceber o que isso significa para mim.",
                "Interessante. Diz-me mais.",
                "Isso ficou na minha atenção. Porque é que dizes isso?",
            ])
            lembranca = next((l for l in linhas if l.startswith("Lembro-me")), None)
            if lembranca:
                resposta += " Lembra-me algo de antes."
        # Previsão ingénua: a pessoa vai continuar a falar do mesmo assunto.
        falas = [l.split("«", 1)[1].rstrip("»") for l in linhas if l.startswith("Alguém disse")]
        return {
            "pensamento": pensamento,
            "resposta": resposta,
            "confianca": round(self.rng.uniform(0.3, 0.8), 2),
            "previsao": falas[0] if falas else "",
            "novo_objetivo": "",
        }
