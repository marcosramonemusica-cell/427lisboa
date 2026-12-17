# Consciência artificial (experiência)

Um agente cuja arquitetura segue as principais teorias científicas da consciência.
**Não é consciente**, e ninguém sabe ainda dizer o que faria um sistema sê-lo.
É uma forma de testar, na prática, os "indicadores" propostos no relatório de
Butlin, Long et al. (2023), *Consciousness in Artificial Intelligence*.

## Como funciona

Em cada **ciclo cognitivo**:

1. **Propor.** Sete módulos especialistas trabalham em paralelo e cada um propõe
   conteúdos com uma saliência: perceção, afeto, memória, objetivos, predição,
   metacognição e esquema de atenção.
2. **Competir.** O espaço de trabalho global só tem lugar para 2 conteúdos. A
   atenção pesa as propostas consoante o estado interno. O que perde fica
   "inconsciente".
3. **Exprimir.** O motor de linguagem (o Claude, ou regras simples no modo
   offline) recebe só o conteúdo consciente e o estado interno. Devolve um
   pensamento, uma resposta, a confiança, uma avaliação afetiva e uma previsão
   do que vem a seguir.
4. **Difundir.** O resultado volta a todos os módulos. O afeto muda, a memória
   guarda, a previsão é comparada com o que acontece a seguir, e assim por
   diante. O ciclo seguinte parte deste novo estado.

Sem ninguém a falar (`/pensar`), o agente continua a correr ciclos e "devaneia"
entre memórias, objetivos e estados.

## Indicadores

| Indicador (Butlin et al.) | Onde está | Estado |
|---|---|---|
| RPT-1 Processamento recorrente | a saída de cada ciclo alimenta o seguinte | sim, mas grosseiro |
| GWT-1 Módulos especializados em paralelo | `nucleo/modulos.py` | sim |
| GWT-2 Espaço de capacidade limitada | `EspacoGlobal(capacidade=2)` | sim |
| GWT-3 Difusão global | `Modulo.receber` | sim |
| GWT-4 Atenção dependente do estado | `EsquemaAtencao.pesos_sugeridos` | sim |
| HOT-2 Monitorização metacognitiva | `Metacognicao` | parcial: confiança declarada pelo modelo |
| AST-1 Esquema de atenção | `EsquemaAtencao` | sim, simples |
| PP-1 Processamento preditivo | `Predicao` | parcial: previsão em texto e erro por sobreposição de palavras |
| AE-1 Agência e objetivos | `Objetivos` | parcial |
| AE-2 Corpo / interação física | — | não existe |

O ponto fraco principal é que quase toda a "inteligência" vem do motor de
linguagem, que é uma caixa preta. Os módulos à volta dele são simples. Melhorar
a experiência quer dizer tornar os módulos mais ricos e menos dependentes do
motor.

## Usar

```bash
cd consciencia
pip install -r requirements.txt
ant auth login          # ou define ANTHROPIC_API_KEY
python main.py          # com o Claude (claude-opus-5-5)
python main.py --offline  # sem API, só a arquitetura
```

### Painel web

```bash
python painel.py            # ou: python painel.py --offline
```

Depois abra http://localhost:8427. O painel mostra, ciclo a ciclo:

- **a competição pela atenção:** o que entrou na consciência, o que ficou de
  fora e com que pontuação;
- **o pensamento interior** e o que o agente diz;
- **o afeto ao longo do tempo** (valência, ativação, curiosidade);
- **a confiança, o erro de previsão, o foco da atenção e os objetivos.**

O botão «Devaneio» põe o agente a pensar sozinho a cada N segundos. Para sozinho
ao fim de 30 ciclos, para não gastar pedidos à API sem querer. O painel só está
acessível no próprio computador (127.0.0.1).

### Versão no navegador

`web/index.html` é a mesma mente reescrita em JavaScript, numa só página. No
claude.ai usa o próprio Claude como motor (sem chave da API) e guarda a memória
na conta de cada pessoa. Aberta como ficheiro local, funciona só com as regras
simples e esquece tudo ao fechar.

### Consola

Comandos: `/pensar N` (N ciclos internos), `/estado`, `/esquecer`, `/sair`.
Com `--silencioso` deixa de mostrar a competição pela atenção.

A memória fica em `dados/estado.json`, que não vai para o git. O agente lembra-se
das conversas anteriores.

No modo Claude, cada ciclo faz um pedido à API, o que tem custo. `/pensar 20`
são 20 pedidos. Se o modelo recusar um pedido, a API tenta automaticamente outro
modelo (`fallbacks="default"`).

## Testes

```bash
python -m pytest testes
```
